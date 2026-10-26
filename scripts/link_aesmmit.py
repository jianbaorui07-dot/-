#!/usr/bin/env python3
"""Index existing AesMMIT image/instruction relationships without copying labels."""
import collections
import fcntl
import hashlib
import json
import sqlite3
from pathlib import PurePosixPath

import collect
from link_crello import archive_reader


def link_pending():
    queue = collect.WORK / "staging"
    output = collect.CAT / "pending/derived"
    with (queue / "collector.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        db = sqlite3.connect("file:" + str((queue / "state/dedup.sqlite").resolve()) + "?mode=ro", uri=True)
        try:
            records = [json.loads(data) for (data,) in db.execute("SELECT data FROM records WHERE source='aesmmit' ORDER BY rowid")]
        finally:
            db.close()
        source = next(s for s in json.loads((collect.ROOT / "intake/sources.json").read_text()) if s["id"] == "aesmmit")
        label_record = next(r for r in records if r["source_record_id"].endswith(".json"))
        asset = label_record["assets"][0]
        collect.hf_files(source["hf_repo"], source["revision"])
        expected = collect.HF_FILE_INFO[source["hf_repo"]][label_record["source_record_id"]]["lfs"]["sha256"]
        if expected != asset["sha256"]:
            raise ValueError("Archived labels differ from the pinned source revision")
        cache = collect.WORK / "aesmmit-labels-verified.json"
        if not cache.exists():
            with archive_reader(asset["archive"]) as archive:
                cache.write_bytes(archive.extractfile(asset["member"]).read())
        with cache.open("rb") as payload:
            if hashlib.file_digest(payload, "sha256").hexdigest() != expected:
                raise ValueError("Instruction label checksum mismatch")
        annotations = json.loads(cache.read_text())
        grouped = collections.defaultdict(list)
        raw_paths = collections.defaultdict(set)
        for index, row in enumerate(annotations):
            path = row.get("image")
            if not isinstance(path, str) or not path:
                continue
            key = PurePosixPath(path).name
            grouped[key].append(index)
            raw_paths[key].add(path)
        if any(len(paths) > 1 for paths in raw_paths.values()):
            raise ValueError("Ambiguous instruction image basename")
        linked, missing, contents, present = [], [], set(), set()
        total_images = 0
        for record in records:
            for image in (a for a in record["assets"] if a["role"] == "image"):
                total_images += 1
                key = PurePosixPath(record["source_record_id"]).name
                indices = grouped.get(key, [])
                if not indices:
                    missing.append(record["source_record_id"])
                    continue
                present.add(key)
                contents.add(image["sha256"])
                linked.append({"source": "aesmmit", "image_id": record["source_record_id"],
                               "catalog_state": "pending_material_upload", "image": image,
                               "annotation_table": asset, "annotation_row_indices": indices,
                               "annotation_source_revision": source["revision"],
                               "task_types": dict(collections.Counter(str(annotations[i].get("type")) for i in indices)),
                               "question_types": dict(collections.Counter(str(annotations[i].get("qtype")) for i in indices)),
                               "license": record["license"], "source_url": record["source_url"]})
        collect.write_jsonl(output / "aesmmit-instructions.jsonl", (json.dumps(r, ensure_ascii=False) for r in linked))
        report = {"updated_at": collect.now(), "catalog_state": "pending_material_upload",
                  "annotation_source_repo": source["hf_repo"], "annotation_source_revision": source["revision"],
                  "annotation_sha256": expected, "annotation_rows": len(annotations),
                  "unique_annotated_image_paths": len(grouped), "annotation_paths_with_collected_images": len(present),
                  "annotation_paths_without_collected_images": len(grouped) - len(present),
                  "collected_image_records": total_images, "linked_image_records": len(linked),
                  "unique_linked_image_contents": len(contents), "duplicate_linked_image_references": len(linked) - len(contents),
                  "missing_annotation_image_ids": missing,
                  "association_errors": len(missing),
                  "indexed_instruction_rows": sum(len(r["annotation_row_indices"]) for r in linked),
                  "annotation_origin": "Publisher's LLaVA-format instruction labels; conversational roles do not establish human authorship.",
                  "human_visual_review": "not_performed", "model_training": "not_performed"}
        collect.jwrite(output / "aesmmit-summary.json", report)
        return report


if __name__ == "__main__":
    print(json.dumps(link_pending(), ensure_ascii=False, indent=2))
