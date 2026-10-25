"""Store large logical archives as verified chunks on the repository data branch."""
import hashlib
import json
import os
import subprocess
import base64
import tempfile
from pathlib import Path

BRANCH = "corpus-data"
CHUNK_BYTES = 32 * 1024 ** 2


def github_api(repository, path, method="GET", payload=None):
    command = ["gh", "api", "--method", method, "repos/" + repository + "/" + path]
    with tempfile.NamedTemporaryFile("w", suffix=".json") as body:
        if payload is not None:
            json.dump(payload, body)
            body.flush()
            command += ["--input", body.name]
        result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError("GitHub Git API failed: " + result.stderr[-1000:])
    return json.loads(result.stdout) if result.stdout.strip() else {}


def api_blob(repository, data, work):
    expected = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    cache = work / "api-uploaded-blobs" / expected
    if cache.exists():
        try:
            github_api(repository, "git/blobs/" + expected, method="HEAD")
            return expected
        except RuntimeError as error:
            if "HTTP 404" not in str(error):
                raise
    value = github_api(repository, "git/blobs", "POST", {"encoding": "base64", "content": base64.b64encode(data).decode("ascii")})
    if value.get("sha") != expected:
        raise ValueError("Uploaded Git object checksum mismatch")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(expected + "\n")
    return expected


def publish_api_package(path, root, work, catalog, kind):
    repository = os.environ.get("COLLECTION_REPOSITORY", "jianbaorui07-dot/-")
    chunks, full = [], hashlib.sha256()
    with path.open("rb") as payload:
        while data := payload.read(CHUNK_BYTES):
            full.update(data)
            sha256 = hashlib.sha256(data).hexdigest()
            blob = api_blob(repository, data, work)
            chunks.append({"path": "packages/" + sha256[:2] + "/" + sha256 + ".part", "git_blob": blob,
                           "sha256": sha256, "bytes": len(data)})
    manifest = {"archive": path.name, "storage": "git_chunks", "branch": BRANCH, "kind": kind,
                "bytes": path.stat().st_size, "sha256": full.hexdigest(), "chunks": chunks}
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    manifest_blob = api_blob(repository, manifest_text.encode(), work)
    elements = [{"path": p["path"], "mode": "100644", "type": "blob", "sha": p["git_blob"]} for p in chunks]
    elements.append({"path": "archives/" + path.name + ".json", "mode": "100644", "type": "blob", "sha": manifest_blob})
    for attempt in range(4):
        parent = github_api(repository, "git/ref/heads/" + BRANCH)["object"]["sha"]
        base_tree = github_api(repository, "git/commits/" + parent)["tree"]["sha"]
        tree = github_api(repository, "git/trees", "POST", {"base_tree": base_tree, "tree": elements})["sha"]
        commit = github_api(repository, "git/commits", "POST", {
            "message": "Archive verified corpus package " + path.name, "tree": tree, "parents": [parent],
            "author": {"name": "Design Archive", "email": "design-archive@users.noreply.github.com"}})["sha"]
        try:
            github_api(repository, "git/refs/heads/" + BRANCH, "PATCH", {"sha": commit, "force": False})
        except RuntimeError:
            if github_api(repository, "git/ref/heads/" + BRANCH)["object"]["sha"] != commit:
                if attempt == 3:
                    raise
                continue
        destination = catalog / "packages" / (path.name + ".json")
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_suffix(".json.tmp")
        temporary.write_text(manifest_text)
        temporary.replace(destination)
        print(json.dumps({"archived": path.name, "storage": "git_chunks", "transport": "github_git_api",
                          "kind": kind, "bytes": manifest["bytes"], "parts": len(chunks)}), flush=True)
        return manifest
    raise RuntimeError("Cannot update corpus data branch")


def publish_git_package(path, root, work, catalog, kind="assets"):
    path, root, work, catalog = map(Path, (path, root, work, catalog))
    config_path = root / "intake/storage.json"
    config = json.loads(config_path.read_text()) if config_path.exists() else {}
    if config.get("transport") == "github_git_api":
        return publish_api_package(path, root, work, catalog, kind)
    index = work / "corpus-data.index"
    env = dict(os.environ, GIT_INDEX_FILE=str(index))

    def git(*args, input=None, check=True):
        result = subprocess.run(["git", *args], cwd=root, env=env, input=input, text=True, capture_output=True)
        if check and result.returncode:
            raise RuntimeError("Data branch operation failed: " + result.stderr[-1000:])
        return result

    chunks, full = [], hashlib.sha256()
    with path.open("rb") as payload:
        while data := payload.read(CHUNK_BYTES):
            full.update(data)
            sha256 = hashlib.sha256(data).hexdigest()
            temporary = work / (sha256 + ".part")
            temporary.write_bytes(data)
            blob = git("hash-object", "-w", str(temporary)).stdout.strip()
            temporary.unlink()
            chunks.append({"path": "packages/" + sha256[:2] + "/" + sha256 + ".part",
                           "git_blob": blob, "sha256": sha256, "bytes": len(data)})
    manifest = {"archive": path.name, "storage": "git_chunks", "branch": BRANCH, "kind": kind,
                "bytes": path.stat().st_size, "sha256": full.hexdigest(), "chunks": chunks}
    text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    temporary = work / "package-manifest.json"
    temporary.write_text(text)
    manifest_blob = git("hash-object", "-w", str(temporary)).stdout.strip()
    temporary.unlink()
    for attempt in range(4):
        remote = git("ls-remote", "origin", "refs/heads/" + BRANCH).stdout.strip()
        parent = remote.split()[0] if remote else None
        if parent:
            git("fetch", "--quiet", "origin", "refs/heads/" + BRANCH)
            git("read-tree", parent)
        else:
            git("read-tree", "--empty")
        for chunk in chunks:
            git("update-index", "--add", "--cacheinfo", "100644", chunk["git_blob"], chunk["path"])
        git("update-index", "--add", "--cacheinfo", "100644", manifest_blob, "archives/" + path.name + ".json")
        tree = git("write-tree").stdout.strip()
        args = ["-c", "user.name=Design Archive", "-c", "user.email=design-archive@users.noreply.github.com", "commit-tree", tree]
        if parent:
            args.extend(["-p", parent])
        commit = git(*args, input="Archive verified corpus package " + path.name + "\n").stdout.strip()
        pushed = git("-c", "pack.window=0", "-c", "pack.compression=1", "push", "origin", commit + ":refs/heads/" + BRANCH, check=False)
        if pushed.returncode == 0:
            git("update-ref", "refs/remotes/origin/" + BRANCH, commit)
            destination = catalog / "packages" / (path.name + ".json")
            destination.parent.mkdir(parents=True, exist_ok=True)
            temp = destination.with_suffix(".json.tmp")
            temp.write_text(text)
            temp.replace(destination)
            print(json.dumps({"archived": path.name, "storage": "git_chunks", "bytes": manifest["bytes"], "parts": len(chunks)}), flush=True)
            return manifest
        if attempt == 3:
            raise RuntimeError("Cannot publish corpus data branch: " + pushed.stderr[-1000:])
    raise RuntimeError("Cannot publish corpus data branch")


if __name__ == "__main__":
    import argparse
    import collect
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", type=Path)
    args = parser.parse_args()
    for archive in args.archives:
        publish_git_package(archive.resolve(), collect.ROOT, collect.WORK, collect.CAT)
