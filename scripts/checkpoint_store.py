"""Keep the resumable SQLite checkpoint in verified repository data chunks."""
import datetime
import gzip
import hashlib
import json
import shutil
import sqlite3
from pathlib import Path

from archive_store import publish_git_package


def digest_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as payload:
        for block in iter(lambda: payload.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_database(root, work, catalog, state):
    database = state / "dedup.sqlite"
    if database.exists():
        return
    checkpoint = state / "checkpoint.json"
    if not checkpoint.exists():
        for path in state.glob("*.json"):
            if json.loads(path.read_text()).get("records", 0):
                raise RuntimeError("Dedup database is missing and no verified checkpoint is available")
        return
    from restore_archive import restore_archive
    info = json.loads(checkpoint.read_text())
    archive = restore_archive(info["archive"], work / "checkpoints", root=root, catalog=catalog,
                              repository=info["repository"])
    temporary = database.with_suffix(".sqlite.restore")
    with gzip.open(archive, "rb") as source, temporary.open("wb") as out:
        shutil.copyfileobj(source, out, 1024 * 1024)
    if temporary.stat().st_size != info["database_bytes"] or digest_file(temporary) != info["database_sha256"]:
        raise ValueError("Recovered database checksum mismatch")
    with sqlite3.connect(temporary) as db:
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("Recovered SQLite checkpoint is invalid")
        counts = {table: db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] for table in ("assets", "records")}
        if counts != info["table_counts"]:
            raise ValueError("Recovered checkpoint row counts differ")
    temporary.replace(database)
    archive.unlink()


def save_checkpoint(root, work, catalog, state, repository):
    database = state / "dedup.sqlite"
    snapshot = work / "dedup-snapshot.sqlite"
    snapshot.unlink(missing_ok=True)
    source = sqlite3.connect(database)
    target = sqlite3.connect(snapshot)
    try:
        source.backup(target)
        counts = {table: target.execute("SELECT COUNT(*) FROM " + table).fetchone()[0] for table in ("assets", "records")}
    finally:
        target.close()
        source.close()
    checksum = digest_file(snapshot)
    destination = state / "checkpoint.json"
    if destination.exists():
        previous = json.loads(destination.read_text())
        if previous["database_sha256"] == checksum:
            snapshot.unlink()
            return previous
    name = "state-" + checksum + ".sqlite.gz"
    archive = work / name
    with snapshot.open("rb") as payload, archive.open("wb") as out:
        with gzip.GzipFile(filename="", mode="wb", fileobj=out, compresslevel=1, mtime=0) as zipped:
            shutil.copyfileobj(payload, zipped, 1024 * 1024)
    publish_git_package(archive, root, work, catalog, kind="checkpoint")
    info = {"version": 1, "repository": repository, "archive": name,
            "database_sha256": checksum, "database_bytes": snapshot.stat().st_size,
            "table_counts": counts, "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    temporary = destination.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(info, indent=2) + "\n")
    temporary.replace(destination)
    snapshot.unlink()
    archive.unlink()
    return info
