#!/usr/bin/env python3
"""Remote-only collection. Actual files go to this repository's Releases."""
from __future__ import annotations
import argparse, collections, copy, csv, datetime as dt, gzip, hashlib, io, json, os
import re, sqlite3, subprocess, sys, tarfile, time, urllib.parse, zipfile
import concurrent.futures, threading
from pathlib import Path
import requests
from PIL import Image, ImageOps, ImageStat
from catalog_io import read_jsonl, write_jsonl

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".collection-work"
STATE = ROOT / "state"
CAT = ROOT / "catalog"
REPO = os.environ.get("COLLECTION_REPOSITORY", "jianbaorui07-dot/-")
RUN = os.environ.get("COLLECTION_RUN", dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M%S"))
TAG = "design-corpus-v1"
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Jianbaorui-Design-Archive/1.0 (+https://github.com/" + REPO + ")"})
HF_FILE_INFO = {}
RECOVERY_TARS = collections.OrderedDict()
RECOVERY_INDEX = None
HTTP_THREADS = threading.local()
for directory in (WORK, STATE, CAT):
    directory.mkdir(parents=True, exist_ok=True)

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def request(url, *, stream=False, headers=None, method="GET"):
    hdr = dict(headers or {})
    if urllib.parse.urlsplit(url).hostname == "api.github.com" and os.environ.get("GH_TOKEN"):
        hdr["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    for attempt in range(3):
        try:
            session = SESSION
            if threading.current_thread() is not threading.main_thread():
                if not hasattr(HTTP_THREADS, "session"):
                    HTTP_THREADS.session = requests.Session()
                    HTTP_THREADS.session.headers.update(SESSION.headers)
                session = HTTP_THREADS.session
            response = session.request(method, url, headers=hdr, stream=stream, timeout=(20, 75))
            if response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                response.close()
                time.sleep(min(8, 2 ** attempt))
                continue
            response.raise_for_status()
            return response
        except requests.RequestException:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("request exhausted")

def get_json(url):
    with request(url) as response:
        return response.json()

def get_bytes(url):
    with request(url) as response:
        return response.content

def get_text(url):
    return get_bytes(url).decode("utf-8", errors="replace")

def clean_path(path):
    parts = [p for p in str(path).replace("\\", "/").split("/") if p not in ("", ".", "..")]
    return "/".join(parts)[-450:]

def jwrite(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)

def command(args, *, check=True):
    result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    if check and result.returncode:
        raise RuntimeError("command failed: " + " ".join(args[:3]) + ": " + result.stderr[-1200:])
    return result

def image_properties(data):
    try:
        with Image.open(io.BytesIO(data)) as original:
            im = ImageOps.exif_transpose(original).convert("RGB")
            w, h = im.size
            normalized = im.copy()
            normalized.thumbnail((1024, 1024))
            pixel_sha = hashlib.sha256(str(normalized.size).encode() + normalized.tobytes()).hexdigest()
            gray = im.convert("L").resize((9, 8))
            values = list(gray.getdata())
            dh = sum((values[y*9+x] > values[y*9+x+1]) << (y*8+x) for y in range(8) for x in range(8))
            mean = [round(x) for x in ImageStat.Stat(im.resize((32, 32))).mean]
            entropy = im.convert("L").resize((64, 64)).entropy()
            return {"width": w, "height": h, "pixel_sha": pixel_sha, "dhash": "%016x" % dh,
                    "mean": mean, "entropy": entropy}, im
    except Exception:
        return {}, None

class RangeFile(io.RawIOBase):
    """Seekable HTTP reader. Does not download a whole large ZIP to disk."""
    def __init__(self, url):
        self.url = url
        self.position = 0
        self.block_size = 4 * 1024 * 1024
        self.cache = collections.OrderedDict()
        with request(url, stream=True, headers={"Range": "bytes=0-0", "Accept-Encoding": "identity"}) as response:
            cr = response.headers.get("Content-Range", "")
            if response.status_code != 206 or "/" not in cr:
                raise RuntimeError("HTTP Range not supported by archive source")
            self.size = int(cr.rsplit("/", 1)[1])
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.position
    def seek(self, offset, whence=0):
        self.position = offset if whence == 0 else self.position + offset if whence == 1 else self.size + offset
        if self.position < 0: raise ValueError("negative seek")
        return self.position
    def read(self, size=-1):
        if size < 0: size = self.size - self.position
        end = min(self.size, self.position + size)
        pieces = []
        while self.position < end:
            block = self.position // self.block_size
            if block not in self.cache:
                start = block * self.block_size
                last = min(start + self.block_size, self.size) - 1
                with request(self.url, headers={"Range": "bytes=%d-%d" % (start, last),
                                               "Accept-Encoding": "identity"}) as response:
                    if response.status_code != 206:
                        raise RuntimeError("archive server stopped honoring HTTP Range")
                    self.cache[block] = response.content
                if len(self.cache) > 4: self.cache.popitem(last=False)
            self.cache.move_to_end(block)
            offset = self.position % self.block_size
            data = self.cache[block][offset:offset + min(end-self.position, self.block_size-offset)]
            if not data: raise EOFError("short range response")
            pieces.append(data)
            self.position += len(data)
        return b"".join(pieces)

def file_item(identity, path, data, metadata=None, cursor=None, role=None):
    ext = Path(path).suffix.lower()
    role = role or ("image" if ext in (".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff") else
                    "vector" if ext == ".svg" else
                    "native" if ext in (".blend", ".glb", ".gltf", ".ttf", ".otf", ".woff", ".woff2", ".obj", ".fbx") else
                            "video" if ext in (".mp4", ".webm", ".mov") else "annotation")
    return {"id": str(identity), "metadata": metadata or {},
            "assets": [{"path": clean_path(path), "data": data, "role": role}],
            "cursor": cursor}

def recovered_bytes(*, sha=None, size=None, crc32=None):
    global RECOVERY_INDEX
    database = STATE / "dedup.sqlite"
    if not database.exists(): return None
    if RECOVERY_INDEX is None:
        db = sqlite3.connect(database)
        try:
            rows = db.execute("SELECT sha,bytes,crc32,member,local_path FROM recovered_assets").fetchall()
        finally:
            db.close()
        RECOVERY_INDEX = {}
        for digest, length, crc, member, local in rows:
            RECOVERY_INDEX[digest] = (member, local)
            RECOVERY_INDEX[(length, crc)] = (member, local)
    row = RECOVERY_INDEX.get(sha if sha else (size, crc32))
    if not row or not row[1] or not Path(row[1]).exists(): return None
    member, local = row
    if local not in RECOVERY_TARS:
        RECOVERY_TARS[local] = tarfile.open(local)
        if len(RECOVERY_TARS) > 4:
            _, old = RECOVERY_TARS.popitem(last=False)
            old.close()
    RECOVERY_TARS.move_to_end(local)
    return RECOVERY_TARS[local].extractfile(member).read()

def zip_items(url, source, cursor, prefix=""):
    start = int(cursor or 0)
    include = re.compile(source.get("include", r".*"), re.I)
    exclude = re.compile(source.get("exclude", r"^$"), re.I)
    reader = None
    try:
        reader = RangeFile(url)
        archive = zipfile.ZipFile(reader)
    except Exception as error:
        if reader: reader.close()
        local = WORK / (source["id"] + "-archive.zip")
        if not local.exists():
            partial = local.with_suffix(".zip.part")
            with request(url, stream=True) as response, partial.open("wb") as out:
                if int(response.headers.get("Content-Length", "0")) > 5 * 1024 ** 3:
                    raise RuntimeError("large non-range archive requires another transport")
                total = 0
                for block in response.iter_content(1024 * 1024):
                    total += len(block)
                    if total > 5 * 1024 ** 3:
                        raise RuntimeError("large non-range archive requires another transport")
                    out.write(block)
            partial.replace(local)
        archive = zipfile.ZipFile(local)
    with archive:
        entries = [x for x in archive.infolist() if not x.is_dir() and include.search(x.filename)
                   and not exclude.search(x.filename) and not x.filename.startswith("__MACOSX/")]
        for index in range(start, len(entries)):
            entry = entries[index]
            data = recovered_bytes(size=entry.file_size, crc32=entry.CRC)
            if data is None: data = archive.read(entry)
            yield file_item(prefix + entry.filename, prefix + entry.filename, data,
                            {"archive_url": url, "source_path": entry.filename},
                            index + 1)
    if reader: reader.close()

def hf_files(repo, revision=None):
    suffix = "/revision/" + urllib.parse.quote(revision, safe="") if revision else ""
    payload = get_json("https://huggingface.co/api/datasets/" + repo + suffix + "?blobs=true")
    HF_FILE_INFO[repo] = {x["rfilename"]: x for x in payload.get("siblings", []) if "rfilename" in x}
    return sorted(x["rfilename"] for x in payload.get("siblings", []) if "rfilename" in x)

def hf_url(repo, path, revision=None):
    return "https://huggingface.co/datasets/" + repo + "/resolve/" + (revision or "main") + "/" + urllib.parse.quote(path, safe="/")

def hf_asset_bytes(source, path):
    info = HF_FILE_INFO[source["hf_repo"]][path]
    digest = info.get("lfs", {}).get("sha256")
    cache = WORK / "hf-cache" / digest if digest else None
    if cache and cache.exists():
        data = cache.read_bytes()
        if hashlib.sha256(data).hexdigest() == digest:
            return data
        cache.unlink(missing_ok=True)
    data = recovered_bytes(sha=digest) if digest else None
    if data is None:
        data = get_bytes(hf_url(source["hf_repo"], path, source.get("revision")))
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source checksum mismatch: " + source["id"] + "/" + path)
    if cache and re.search(r"\.(png|jpg|jpeg|webp)$", path, re.I):
        cache.parent.mkdir(parents=True, exist_ok=True)
        partial = cache.with_name(digest + ".part-" + str(threading.get_ident()))
        partial.write_bytes(data)
        partial.replace(cache)
    return data

def hf_asset_items(source, cursor):
    paths = [x for x in hf_files(source["hf_repo"], source.get("revision")) if re.search(source["include"], x, re.I)]
    position = cursor or {"file": 0, "entry": 0}
    workers = max(1, min(8, int(source.get("download_workers", 1))))
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=workers) if workers > 1 else None
    pending = {}
    if pool:
        # Load immutable recovery references before the writer transaction grows.
        recovered_bytes(sha="0" * 64)
    try:
        for index in range(position["file"], len(paths)):
            if pool:
                for ahead in range(index, min(len(paths), index + workers)):
                    if ahead not in pending and re.search(r"\.(png|jpg|jpeg|webp)$", paths[ahead], re.I):
                        pending[ahead] = pool.submit(hf_asset_bytes, source, paths[ahead])
            path = paths[index]
            url = hf_url(source["hf_repo"], path, source.get("revision"))
            if path.lower().endswith(".zip"):
                entry_cursor = position.get("entry", 0) if index == position["file"] else 0
                for item in zip_items(url, {**source, "include": source.get("archive_include", r".*")}, entry_cursor, Path(path).stem + "/"):
                    item["cursor"] = {"file": index, "entry": item["cursor"]}
                    yield item
            else:
                data = pending.pop(index).result() if index in pending else hf_asset_bytes(source, path)
                yield file_item(path, path, data, {"url": url}, {"file": index + 1, "entry": 0})
            position = {"file": index + 1, "entry": 0}
            yield {"checkpoint": position}
    finally:
        if pool:
            pool.shutdown(wait=True, cancel_futures=True)
    yield {"complete": True}

def hf_parquet_items(source, cursor):
    import pyarrow.parquet as pq
    paths = [x for x in hf_files(source["hf_repo"], source.get("revision")) if re.search(source.get("include", r"\.parquet$"), x)]
    position = cursor or {"file": 0, "row": 0}
    for file_index in range(position["file"], len(paths)):
        path = paths[file_index]
        local = WORK / (source["id"] + "-" + str(file_index) + ".parquet")
        if not local.exists():
            partial = local.with_suffix(".parquet.part")
            with request(hf_url(source["hf_repo"], path, source.get("revision")), stream=True) as response, partial.open("wb") as out:
                for block in response.iter_content(1024 * 1024): out.write(block)
            partial.replace(local)
        row_start = position.get("row", 0) if file_index == position["file"] else 0
        row_index = 0
        for batch in pq.ParquetFile(local).iter_batches(batch_size=8):
            for row in batch.to_pylist():
                current = row_index
                row_index += 1
                if current < row_start: continue
                identity = str(row.get("id", row.get("uuid", str(file_index) + "-" + str(current))))
                assets = []
                def convert(value, key):
                    if isinstance(value, bytes):
                        if value[:4] in (b"\x89PNG", b"RIFF") or value[:2] == b"\xff\xd8":
                            ext = ".png" if value[:4] == b"\x89PNG" else ".jpg" if value[:2] == b"\xff\xd8" else ".webp"
                            name = identity + "/" + key + ext
                            assets.append({"path": clean_path(name), "data": value, "role": "image"})
                            return {"asset": name}
                        if len(value) > 16384:
                            name = identity + "/" + key + ".bin"
                            assets.append({"path": clean_path(name), "data": value, "role": "annotation"})
                            return {"asset": name}
                        return {"hex": value.hex()}
                    if isinstance(value, dict): return {k: convert(v, key + "-" + k) for k, v in value.items()}
                    if isinstance(value, list): return [convert(v, key + "-" + str(i)) for i, v in enumerate(value)]
                    return value
                metadata = convert(row, "record")
                metadata_bytes = json.dumps(metadata, ensure_ascii=False, default=str).encode()
                assets.append({"path": clean_path(identity + "/record.json"), "data": metadata_bytes, "role": "annotation"})
                yield {"id": identity, "metadata": {"parquet": path, "row": current, "design_id": identity},
                       "assets": assets, "cursor": {"file": file_index, "row": current + 1}}
        local.unlink(missing_ok=True)
        position = {"file": file_index + 1, "row": 0}
        yield {"checkpoint": position}
    yield {"complete": True}

def repo_archive_items(source, cursor):
    revision = source.get("revision") or "refs/heads/" + source.get("branch", "main")
    url = "https://codeload.github.com/" + source["repo"] + "/tar.gz/" + revision
    start = int(cursor or 0)
    include = re.compile(source["include"], re.I)
    with request(url, stream=True) as response:
        response.raw.decode_content = True
        with tarfile.open(fileobj=response.raw, mode="r|gz") as archive:
            index = 0
            for entry in archive:
                if not entry.isfile(): continue
                relative = entry.name.partition("/")[2]
                if not include.search(relative): continue
                current = index
                index += 1
                if current < start: continue
                data = archive.extractfile(entry).read()
                yield file_item(relative, relative, data, {"repository": source["repo"], "source_path": relative}, index)
    yield {"complete": True}

def web_assets(source, cursor):
    from html.parser import HTMLParser
    class Links(HTMLParser):
        def __init__(self): super().__init__(); self.urls = set()
        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if key in ("href", "src") and value:
                    url = urllib.parse.urljoin(source["url"], value)
                    if re.search(source["include"], url, re.I) and not re.search(source.get("exclude", r"^$"), url, re.I): self.urls.add(url)
    parser = Links()
    parser.feed(get_text(source["url"]))
    urls = sorted(parser.urls)
    for index in range(int(cursor or 0), len(urls)):
        url = urls[index]
        yield file_item(url, urllib.parse.urlsplit(url).path.rsplit("/", 1)[-1], get_bytes(url),
                        {"url": url}, index + 1)
    yield {"complete": True}

def polyhaven(source, cursor):
    assets = get_json("https://api.polyhaven.com/assets")
    keys = sorted(assets)
    for index in range(int(cursor or 0), len(keys)):
        key = keys[index]
        metadata = assets[key]
        url = metadata.get("thumbnail_url")
        files = [{"path": key + "/metadata.json", "data": json.dumps(metadata, ensure_ascii=False).encode(), "role": "annotation"}]
        if url:
            files.append({"path": key + "/preview.png", "data": get_bytes(url), "role": "image"})
        file_info = get_json("https://api.polyhaven.com/files/" + urllib.parse.quote(key))
        files.append({"path": key + "/files.json", "data": json.dumps(file_info).encode(), "role": "annotation"})
        yield {"id": key, "metadata": metadata, "assets": files, "cursor": index + 1}
    yield {"complete": True}

def cleveland(source, cursor):
    offset = int(cursor or 0)
    while True:
        payload = get_json("https://openaccess-api.clevelandart.org/api/artworks/?cc0=1&has_image=1&limit=100&skip=" + str(offset))
        rows = payload.get("data", [])
        if not rows: break
        for row in rows:
            offset += 1
            if row.get("share_license_status") != "CC0":
                yield {"checkpoint": offset}
                continue
            image = row.get("images", {}).get("web", {})
            url = image.get("url")
            if not url:
                yield {"checkpoint": offset}
                continue
            metadata = {k: row.get(k) for k in ("id", "accession_number", "title", "type", "culture", "technique", "creators", "creation_date", "url", "share_license_status")}
            metadata["image_url"] = url
            yield file_item(row["id"], str(row["id"]) + ".jpg", get_bytes(url), metadata, offset)
    yield {"complete": True}

def source_items(source, cursor):
    adapter = source["adapter"]
    if adapter == "zip":
        yield from zip_items(source["url"], source, cursor)
        yield {"complete": True}
    elif adapter == "hf_assets": yield from hf_asset_items(source, cursor)
    elif adapter == "hf_parquet": yield from hf_parquet_items(source, cursor)
    elif adapter == "repo_archive": yield from repo_archive_items(source, cursor)
    elif adapter == "web_assets": yield from web_assets(source, cursor)
    elif adapter == "polyhaven": yield from polyhaven(source, cursor)
    elif adapter == "cleveland": yield from cleveland(source, cursor)
    else: raise ValueError("Unsupported adapter " + adapter)

class Package:
    def __init__(self, source):
        self.source = source
        self.number = 0
        self.archive = None
        self.path = None
        self.pending = []
    def add(self, sha, ext, data):
        if self.archive is None or self.path.stat().st_size + len(data) > 220 * 1024 ** 2:
            self.seal()
            self.number += 1
            name = self.source["id"] + "-" + RUN + "-" + str(self.number).zfill(3) + ".tar"
            self.path = WORK / name
            self.archive = tarfile.open(self.path, "w")
        name = "files/" + sha[:2] + "/" + sha + ext
        info = tarfile.TarInfo(name)
        info.size = len(data)
        info.mtime = 0
        self.archive.addfile(info, io.BytesIO(data))
        return self.path.name, name
    def seal(self):
        if self.archive:
            self.archive.close()
            self.pending.append(self.path)
            self.archive = None
    def upload(self):
        self.seal()
        if not self.pending: return
        config = ROOT / "intake/storage.json"
        settings = json.loads(config.read_text()) if config.exists() else {}
        storage = os.environ.get("COLLECTION_STORAGE") or settings.get("mode", "releases")
        if storage == "git_chunks":
            from archive_store import publish_git_package
            for path in self.pending:
                publish_git_package(path, ROOT, WORK, CAT)
                path.unlink()
            self.pending.clear()
            return
        if settings.get("release_upload_enabled") is False:
            raise RuntimeError("Releases upload is awaiting environment credential review and validation")
        command(["gh", "release", "view", TAG, "--repo", REPO])
        for path in self.pending:
            from release_store import release_asset, check_release_metadata, restore_release
            with path.open("rb") as payload:
                checksum = hashlib.file_digest(payload, "sha256").hexdigest()
            asset = release_asset(REPO, TAG, path.name, missing_ok=True)
            if asset is None:
                command(["gh", "release", "upload", TAG, str(path), "--repo", REPO])
                asset = release_asset(REPO, TAG, path.name)
            check_release_metadata(asset, path.name, path.stat().st_size, checksum)
            if asset.get("digest") != "sha256:" + checksum:
                restored = restore_release(path.name, WORK / "release-checks", REPO, TAG,
                                           expected_bytes=path.stat().st_size, expected_sha256=checksum,
                                           asset_id=asset["id"])
                restored.unlink()
            jwrite(CAT / "packages" / (path.name + ".json"), {
                "archive": path.name, "storage": "github_release", "kind": "assets", "repository": REPO,
                "release_tag": TAG, "asset_id": asset["id"], "bytes": path.stat().st_size, "sha256": checksum})
        for path in self.pending:
            path.unlink()
        self.pending.clear()

class Collector:
    def __init__(self, *, preview_root=None):
        self.preview_root = preview_root if preview_root is not None else ROOT / "previews"
        from checkpoint_store import ensure_database
        ensure_database(ROOT, WORK, CAT, STATE)
        self.db = sqlite3.connect(STATE / "dedup.sqlite")
        self.db.execute("CREATE TABLE IF NOT EXISTS assets (sha TEXT PRIMARY KEY, pixel_sha TEXT, archive TEXT, member TEXT, bytes INTEGER, role TEXT, properties TEXT)")
        self.db.execute("CREATE INDEX IF NOT EXISTS pixels ON assets(pixel_sha)")
        self.db.execute("CREATE TABLE IF NOT EXISTS records (source TEXT, identity TEXT, PRIMARY KEY(source,identity))")
        if "data" not in {r[1] for r in self.db.execute("PRAGMA table_info(records)")}:
            self.db.execute("ALTER TABLE records ADD COLUMN data TEXT")
        self.db.execute("CREATE TABLE IF NOT EXISTS source_state (id TEXT PRIMARY KEY, data TEXT NOT NULL)")
        self.db.execute("CREATE TABLE IF NOT EXISTS recovered_assets (sha TEXT PRIMARY KEY, archive TEXT, member TEXT, bytes INTEGER)")
        recovery_columns = {r[1] for r in self.db.execute("PRAGMA table_info(recovered_assets)")}
        for name, kind in (("crc32", "INTEGER"), ("local_path", "TEXT")):
            if name not in recovery_columns:
                self.db.execute("ALTER TABLE recovered_assets ADD COLUMN " + name + " " + kind)
        self.db.execute("CREATE INDEX IF NOT EXISTS recovered_crc ON recovered_assets(bytes,crc32)")
        self.db.commit()
    def export(self, source, state):
        path = CAT / source["category"] / (source["id"] + ".jsonl")
        path.parent.mkdir(parents=True, exist_ok=True)
        def lines():
            for (data,) in self.db.execute("SELECT data FROM records WHERE source=? ORDER BY rowid", (source["id"],)):
                if data is None:
                    raise RuntimeError("Legacy catalog must be imported before exporting")
                yield data
        write_jsonl(path, lines())
        jwrite(STATE / (source["id"] + ".json"), state)
    def collect(self, source, seconds):
        state_path = STATE / (source["id"] + ".json")
        saved = self.db.execute("SELECT data FROM source_state WHERE id=?", (source["id"],)).fetchone()
        state = json.loads(saved[0]) if saved else json.loads(state_path.read_text()) if state_path.exists() else {"id": source["id"], "status": "queued", "cursor": None, "records": 0, "unique_files": 0, "duplicate_references": 0, "images": 0, "vectors": 0, "native_files": 0, "videos": 0, "bytes": 0}
        if state.get("status") == "complete":
            self.export(source, state)
            return
        initial_state = copy.deepcopy(state)
        state["status"] = "in_progress"
        state["updated_at"] = now()
        package = Package(source)
        deadline = time.monotonic() + seconds
        initial_cursor = state.get("cursor")
        iterator = source_items(source, initial_cursor)
        source_error = None
        try:
                for item in iterator:
                    if "complete" in item:
                        state["status"] = "complete"
                        break
                    if "checkpoint" in item:
                        state["cursor"] = item["checkpoint"]
                        if time.monotonic() >= deadline: break
                        continue
                    identity = str(item["id"])
                    if self.db.execute("SELECT 1 FROM records WHERE source=? AND identity=?", (source["id"], identity)).fetchone():
                        state["cursor"] = item.get("cursor", state["cursor"])
                        continue
                    record = {"source": source["id"], "category": source["category"], "source_record_id": identity,
                              "license": source["license"], "source_url": source["source_url"],
                              "metadata": item.get("metadata", {}), "assets": []}
                    for asset in item.get("assets", []):
                        data = asset["data"]
                        sha = hashlib.sha256(data).hexdigest()
                        properties, im = image_properties(data) if asset["role"] == "image" else ({}, None)
                        existing = self.db.execute("SELECT sha,archive,member,bytes FROM assets WHERE sha=?", (sha,)).fetchone()
                        match = "exact"
                        if not existing and properties:
                            existing = self.db.execute("SELECT sha,archive,member,bytes FROM assets WHERE pixel_sha=?", (properties["pixel_sha"],)).fetchone()
                            match = "same_pixels"
                        if existing:
                            canonical, archive, member, canonical_bytes = existing
                            state["duplicate_references"] += 1
                        else:
                            canonical = sha
                            canonical_bytes = len(data)
                            ext = Path(asset["path"]).suffix.lower() or ".bin"
                            if len(ext) > 12: ext = ".bin"
                            recovered = self.db.execute("SELECT archive,member FROM recovered_assets WHERE sha=?", (sha,)).fetchone()
                            archive, member = recovered if recovered else package.add(sha, ext, data)
                            self.db.execute("INSERT INTO assets VALUES(?,?,?,?,?,?,?)", (sha, properties.get("pixel_sha"), archive, member, len(data), asset["role"], json.dumps(properties)))
                            state["unique_files"] += 1
                            state["bytes"] += len(data)
                            counter = {"image": "images", "vector": "vectors", "native": "native_files", "video": "videos"}.get(asset["role"])
                            if counter: state[counter] = state.get(counter, 0) + 1
                            match = "recovered" if recovered else "new"
                            if im is not None and state["images"] <= 24:
                                preview = self.preview_root / source["category"] / source["id"] / (sha[:20] + ".jpg")
                                preview.parent.mkdir(parents=True, exist_ok=True)
                                im.thumbnail((600, 600))
                                im.save(preview, quality=82, optimize=True)
                        if im is not None: im.close()
                        record["assets"].append({"source_path": asset["path"], "sha256": canonical, "role": asset["role"],
                                                 "dedup": match, "archive": archive, "member": member,
                                                 "bytes": canonical_bytes, "source_sha256": sha, "source_bytes": len(data), **properties})
                    self.db.execute("INSERT INTO records(source,identity,data) VALUES(?,?,?)", (source["id"], identity, json.dumps(record, ensure_ascii=False, default=str)))
                    state["records"] += 1
                    state["cursor"] = item.get("cursor", state["cursor"])
                    if state["records"] % 100 == 0:
                        print(json.dumps({"source": source["id"], "records": state["records"], "images": state["images"], "files": state["unique_files"]}), flush=True)
                    if time.monotonic() >= deadline: break
        except Exception as error:
            state["status"] = "retry_pending"
            state["last_error"] = type(error).__name__ + ": " + str(error)[:500]
            source_error = state["last_error"]
            print(json.dumps({"source": source["id"], "error": state["last_error"]}), flush=True)
        finally:
            iterator.close()
        try:
            # Catalog, checkpoint and dedup references become durable together,
            # only after every referenced package is available on GitHub.
            package.upload()
        except Exception as error:
            self.db.rollback()
            state = initial_state
            state["status"] = "retry_pending"
            state["last_error"] = "Upload failed; checkpoint unchanged: " + str(error)[:500]
            print(json.dumps({"source": source["id"], "error": state["last_error"]}), flush=True)
        else:
            if source_error is None:
                state.pop("last_error", None)
        state["updated_at"] = now()
        self.db.execute("INSERT OR REPLACE INTO source_state VALUES(?,?)", (source["id"], json.dumps(state)))
        self.db.commit()
        self.export(source, state)
        print(json.dumps({k: state.get(k) for k in ("id", "status", "records", "images", "vectors", "native_files", "unique_files", "duplicate_references", "bytes")}), flush=True)

def render_collection_status(sources, manifest):
    totals = manifest["totals"]
    states = manifest["sources"]
    shanghai = dt.timezone(dt.timedelta(hours=8))
    updated = dt.datetime.fromisoformat(manifest["updated_at"]).astimezone(shanghai)
    rows = [
        "# 正式入库统计",
        "",
        f"采集发布时自动生成。统计时间为北京时间 {updated:%Y-%m-%d %H:%M:%S}。",
        "",
        "[设计资料目录](README.md) · [校验报告](verification.json) · [待归档资料](pending/README.md)",
        "",
        "## 实际入库",
        "",
        "| 指标 | 数量 |",
        "| --- | ---: |",
        f"| 来源记录 | {totals['records']:,} |",
        f"| 去重后的文件 | {totals['unique_files']:,} |",
        f"| 去重后的位图文件 | {totals['images']:,} |",
        f"| 矢量文件 | {totals['vectors']:,} |",
        f"| 视频文件 | {totals['videos']:,} |",
        f"| 三维／字体等原生文件 | {totals['native_files']:,} |",
        f"| 已合并的重复引用 | {totals['duplicate_references']:,} |",
        f"| 实际资料体积 | {totals['bytes'] / 1024 ** 2:.2f} MiB |",
        "",
        "成图、布局、标注和变体可以引用同一个设计。找逐设计关联时，从资料目录进入对应数据集。",
        "",
        "[资料包清单](packages/) · [机器可读统计](summary.json)",
        "",
        "## 分类与进度",
        "",
        "| 分类 | 来源 | 状态 | 位图 | 矢量／原生 | 记录 |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for source in sources:
        state = states.get(source["id"], {})
        path = Path(source["category"]) / f"{source['id']}.jsonl"
        index = path.with_suffix(".index.json")
        if (CAT / index).is_file():
            path = index
        label = source["name"]
        if state.get("records"):
            label = f"[{label}]({path.as_posix()})"
        status = state.get("status", source.get("status", "queued"))
        other_files = state.get("vectors", 0) + state.get("native_files", 0)
        rows.append(
            f"| {source['category']} | {label} | {status} | "
            f"{state.get('images', 0):,} | {other_files:,} | {state.get('records', 0):,} |"
        )
    rows.extend([
        "",
        "`complete` 表示该来源选定范围已收齐。`in_progress` 表示已收录一部分并保留采集游标。",
        "",
        "[来源及访问条件](../intake/sources.json) · [资料还原与采集接续](../docs/collection.md)",
    ])
    return "\n".join(rows) + "\n"


def publish():
    sources = json.loads((ROOT / "intake/sources.json").read_text())
    collector = Collector()
    for source in sources:
        saved = collector.db.execute("SELECT data FROM source_state WHERE id=?", (source["id"],)).fetchone()
        if saved:
            collector.export(source, json.loads(saved[0]))
    collector.db.close()
    storage_config = ROOT / "intake/storage.json"
    storage_settings = json.loads(storage_config.read_text()) if storage_config.exists() else {}
    durable_checkpoint = storage_settings.get("checkpoint_storage") == "git_chunks"
    if durable_checkpoint:
        from checkpoint_store import save_checkpoint
        save_checkpoint(ROOT, WORK, CAT, STATE, REPO)
    source_ids = {s["id"] for s in sources}
    states = {p.stem: json.loads(p.read_text()) for p in STATE.glob("*.json") if p.stem in source_ids}
    totals = {key: sum(s.get(key, 0) for s in states.values()) for key in ("records", "unique_files", "images", "vectors", "native_files", "videos", "duplicate_references", "bytes")}
    manifest = {"updated_at": now(), "scope": "ongoing_multi_domain_collection", "overall_complete": False,
                "totals": totals, "sources": states, "release_url": "https://github.com/" + REPO + "/releases/tag/" + TAG,
                "data_branch_url": "https://github.com/" + REPO + "/tree/corpus-data"}
    jwrite(CAT / "summary.json", manifest)
    (CAT / "collection-status.md").write_text(render_collection_status(sources, manifest), encoding="utf-8")
    command(["git", "config", "user.name", "Design Archive"])
    command(["git", "config", "user.email", "design-archive@users.noreply.github.com"])
    if durable_checkpoint:
        command(["git", "rm", "--cached", "--ignore-unmatch", "state/dedup.sqlite"])
    command(["git", "add", "catalog", "state"])
    if (ROOT / "previews").exists(): command(["git", "add", "previews"])
    if not command(["git", "diff", "--cached", "--quiet"], check=False).returncode: return
    command(["git", "commit", "-m", "Import actual categorized design assets and deduplicated records"])
    for attempt in range(4):
        if not command(["git", "push", "origin", "HEAD:main"], check=False).returncode: return
        command(["git", "pull", "--rebase", "origin", "main"])
    raise RuntimeError("cannot publish collection commit")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=float, default=42)
    parser.add_argument("--source-minutes", type=float, default=7)
    parser.add_argument("--publish-only", action="store_true")
    args = parser.parse_args()
    if args.publish_only:
        publish()
        return
    storage_path = ROOT / "intake/storage.json"
    storage_settings = json.loads(storage_path.read_text()) if storage_path.exists() else {}
    storage_mode = os.environ.get("COLLECTION_STORAGE") or storage_settings.get("mode", "releases")
    if storage_mode == "releases" and storage_settings.get("release_upload_enabled") is False:
        raise RuntimeError("Releases upload is awaiting environment credential review; no collection was started")
    sources = json.loads((ROOT / "intake/sources.json").read_text())
    selected = os.environ.get("COLLECTION_SOURCES", "all")
    sources = [s for s in sources if s.get("adapter") and s.get("status") not in ("application_required", "license_review", "reference_only")]
    if selected != "all": sources = [s for s in sources if s["id"] in selected.split(",")]
    rotation_path = STATE / "rotation.json"
    rotation = json.loads(rotation_path.read_text()) if rotation_path.exists() else {"next_index": 0}
    offset = rotation.get("next_index", 0) % max(1, len(sources))
    ordered = sources[offset:] + sources[:offset]
    collector = Collector()
    deadline = time.monotonic() + args.minutes * 60
    for index, source in enumerate(ordered):
        remaining = deadline - time.monotonic()
        if remaining < 90: break
        collector.collect(source, min(args.source_minutes * 60, remaining - 30))
        if selected == "all": jwrite(rotation_path, {"next_index": (offset + index + 1) % len(sources)})
        publish()
    collector.db.close()
    publish()

if __name__ == "__main__":
    main()
