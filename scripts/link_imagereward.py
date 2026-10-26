#!/usr/bin/env python3
"""Link verified, cloud-staged ImageReward tables to collected image records."""
import collections
import fcntl
import hashlib
import io
import json
import sqlite3
import tarfile
from pathlib import PurePosixPath

import pyarrow.parquet as pq
import collect


def link_pending():
    queue = collect.WORK / "staging"
    output = collect.CAT / "pending/derived"
    with (queue / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        db = sqlite3.connect("file:" + str((queue / "state/dedup.sqlite").resolve()) + "?mode=ro", uri=True)
        try:
            records = [json.loads(data) for (data,) in db.execute("SELECT data FROM records WHERE source='imagereward' ORDER BY rowid")]
        finally:
            db.close()
        annotations = {}
        splits = {}
        prompt_ids = set()
        tables = {}
        source_revision = None
        for record in records:
            name = record["source_record_id"]
            if not (name.startswith("metadata-") and name.endswith(".parquet")):
                continue
            revision = record["metadata"].get("source_revision")
            if not revision or (source_revision is not None and revision != source_revision):
                raise ValueError("Preference tables must share a pinned source revision")
            source_revision = revision
            asset = record["assets"][0]
            with tarfile.open(collect.WORK / asset["archive"]) as archive:
                data = archive.extractfile(asset["member"]).read()
            if hashlib.sha256(data).hexdigest() != asset["sha256"]:
                raise ValueError("Preference table checksum mismatch")
            table = pq.read_table(io.BytesIO(data))
            splits[name] = table.num_rows
            tables[name] = asset
            for row in table.to_pylist():
                key = "/".join(PurePosixPath(row["image_path"]).parts[-2:])
                if key in annotations:
                    raise ValueError("Ambiguous preference image path: " + key)
                annotations[key] = (name, row)
                prompt_ids.add(row["prompt_id"])
        expected = {"metadata-test.parquet", "metadata-train.parquet", "metadata-validation.parquet"}
        if set(tables) != expected:
            raise ValueError("All three published preference tables are required")
        linked, missing = [], []
        images = 0
        for record in records:
            for image in (a for a in record["assets"] if a["role"] == "image"):
                images += 1
                key = record["source_record_id"]
                if key not in annotations:
                    missing.append(key)
                    continue
                name, row = annotations[key]
                linked.append({"source": "imagereward", "image_id": key,
                               "catalog_state": "pending_material_upload",
                               "annotation_origin": "ImageRewardDB publisher-provided rankings and ratings",
                               "annotation": row, "assets": {"image": image, "annotation_table": tables[name]},
                               "source_url": record["source_url"], "license": record["license"]})
        collect.write_jsonl(output / "imagereward-preferences.jsonl", (json.dumps(r, ensure_ascii=False) for r in linked))
        present_paths = {r["image_id"] for r in linked}
        unique_contents = {r["assets"]["image"]["sha256"] for r in linked}
        report = {"updated_at": collect.now(), "catalog_state": "pending_material_upload", "material_uploaded": False,
                  "annotation_source_repo": "zai-org/ImageRewardDB", "annotation_source_revision": source_revision,
                  "annotation_tables": splits, "annotation_rows": sum(splits.values()),
                  "unique_annotation_image_paths": len(annotations), "unique_prompt_ids": len(prompt_ids),
                  "collected_image_records": images, "linked_image_records": len(linked),
                  "annotation_paths_with_collected_images": len(present_paths),
                  "annotation_paths_without_collected_images": len(annotations) - len(present_paths),
                  "duplicate_annotation_image_paths": 0,
                  "unique_collected_image_contents": len(unique_contents),
                  "duplicate_image_content_references": len(linked) - len(unique_contents),
                  "table_sha256": {name: asset["sha256"] for name, asset in tables.items()},
                  "missing_annotation_image_ids": missing,
                  "classifications_for_collected_images": dict(collections.Counter(r["annotation"]["classification"] for r in linked)),
                  "errors": [], "human_visual_review": "not_performed", "model_training": "not_performed"}
        collect.jwrite(output / "imagereward-summary.json", report)
        return report


if __name__ == "__main__":
    print(json.dumps(link_pending(), ensure_ascii=False, indent=2))
