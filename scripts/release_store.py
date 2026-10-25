"""Read and restore repository Release assets without handling credential values."""
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path

from archive_store import github_api


def release_asset(repository, tag, name, asset_id=None, *, missing_ok=False):
    if asset_id is not None:
        if int(asset_id) <= 0:
            raise ValueError("Invalid Release asset id")
        asset = github_api(repository, "releases/assets/" + str(int(asset_id)))
    else:
        release = github_api(repository, "releases/tags/" + tag)
        asset = next((item for item in release.get("assets", []) if item["name"] == name), None)
        if asset is None:
            page = 1
            while True:
                items = github_api(repository, "releases/" + str(release["id"]) + "/assets?per_page=100&page=" + str(page))
                asset = next((item for item in items if item["name"] == name), None)
                if asset is not None or len(items) < 100:
                    break
                page += 1
        if asset is None:
            if missing_ok:
                return None
            raise ValueError("Release asset is not present: " + name)
    if asset.get("name") != name or asset.get("state") != "uploaded":
        raise ValueError("Release asset name or upload state differs: " + name)
    return asset


def check_release_metadata(asset, name, expected_bytes=None, expected_sha256=None):
    if asset.get("name") != name or asset.get("state") != "uploaded":
        raise ValueError("Release asset is not fully uploaded: " + name)
    if expected_bytes is not None and asset.get("size") != expected_bytes:
        raise ValueError("Release asset size differs: " + name)
    digest = asset.get("digest") or ""
    server_sha = digest.removeprefix("sha256:") if re.fullmatch(r"sha256:[0-9a-f]{64}", digest) else None
    if expected_sha256 and server_sha and expected_sha256 != server_sha:
        raise ValueError("Release asset checksum metadata differs: " + name)
    return expected_sha256 or server_sha


def restore_release(name, output_dir, repository, tag, *, expected_bytes=None, expected_sha256=None, asset_id=None):
    if Path(name).name != name or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("Invalid Release asset filename")
    asset = release_asset(repository, tag, name, asset_id)
    expected_sha256 = check_release_metadata(asset, name, expected_bytes, expected_sha256)
    expected_bytes = asset["size"] if expected_bytes is None else expected_bytes
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / name

    def valid(path):
        if not path.exists() or path.stat().st_size != expected_bytes:
            return False
        if expected_sha256:
            with path.open("rb") as payload:
                return hashlib.file_digest(payload, "sha256").hexdigest() == expected_sha256
        return True

    if valid(destination):
        return destination
    with tempfile.TemporaryDirectory(prefix="release-", dir=output_dir) as temporary:
        candidate = Path(temporary) / name
        command = ["gh", "api", "repos/" + repository + "/releases/assets/" + str(asset["id"]),
                   "-H", "Accept: application/octet-stream"]
        with candidate.open("wb") as out:
            result = subprocess.run(command, stdout=out, stderr=subprocess.PIPE)
        if result.returncode:
            raise RuntimeError("Release asset download failed: " + result.stderr.decode(errors="replace")[-1000:])
        if not valid(candidate):
            raise ValueError("Downloaded Release asset size or SHA-256 differs: " + name)
        candidate.replace(destination)
    return destination
