"""Write bounded JSONL parts and read both legacy and partitioned catalogs."""
import hashlib
import json
from pathlib import Path

PART_BYTES = 16 * 1024 ** 2


def write_jsonl(path, lines, part_bytes=None):
    path = Path(path)
    part_bytes = part_bytes or PART_BYTES
    path.parent.mkdir(parents=True, exist_ok=True)
    parts, temporary_paths = [], []
    out = None
    count = size = total = 0
    digest = hashlib.sha256()

    def open_part():
        target = path.with_name(path.stem + ".part-" + str(len(parts)).zfill(5) + ".jsonl.tmp")
        temporary_paths.append(target)
        return target.open("wb")

    def seal():
        out.close()
        parts.append({"path": temporary_paths[-1].name.removesuffix(".tmp"), "records": count,
                      "bytes": size, "sha256": digest.hexdigest()})

    try:
        out = open_part()
        for line in lines:
            data = (line.rstrip("\n") + "\n").encode("utf-8")
            if count and size + len(data) > part_bytes:
                seal()
                count = size = 0
                digest = hashlib.sha256()
                out = open_part()
            out.write(data)
            digest.update(data)
            count += 1
            total += 1
            size += len(data)
        seal()
        index_path = path.with_suffix(".index.json")
        if len(parts) == 1:
            temporary_paths[0].replace(path)
            index_path.unlink(missing_ok=True)
            keep = set()
        else:
            for temporary, part in zip(temporary_paths, parts):
                temporary.replace(path.parent / part["path"])
            index = {"version": 1, "format": "jsonl_shards", "records": total, "parts": parts}
            temporary_index = index_path.with_suffix(".json.tmp")
            temporary_index.write_text(json.dumps(index, indent=2) + "\n")
            temporary_index.replace(index_path)
            path.unlink(missing_ok=True)
            keep = {p["path"] for p in parts}
        for old in path.parent.glob(path.stem + ".part-*.jsonl"):
            if old.name not in keep:
                old.unlink()
    finally:
        if out and not out.closed:
            out.close()
        for temporary in temporary_paths:
            temporary.unlink(missing_ok=True)
    return total


def read_jsonl(path):
    path = Path(path)
    index_path = path.with_suffix(".index.json")
    if not index_path.exists():
        with path.open(encoding="utf-8") as source:
            for line in source:
                yield json.loads(line)
        return
    index = json.loads(index_path.read_text())
    total = 0
    for part in index["parts"]:
        name = part["path"]
        if Path(name).name != name or not name.startswith(path.stem + ".part-"):
            raise ValueError("Invalid catalog part path")
        data = (path.parent / name).read_bytes()
        if len(data) != part["bytes"] or hashlib.sha256(data).hexdigest() != part["sha256"]:
            raise ValueError("Catalog part checksum mismatch: " + name)
        rows = data.splitlines()
        if len(rows) != part["records"]:
            raise ValueError("Catalog part row count mismatch: " + name)
        total += len(rows)
        for line in rows:
            yield json.loads(line)
    if total != index["records"]:
        raise ValueError("Catalog index row count mismatch")
