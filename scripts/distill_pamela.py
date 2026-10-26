#!/usr/bin/env python3
"""Prepare individual PAMELA rating targets from archived-hash-verified metadata."""
import argparse
import collections
import hashlib
import json
import math
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath

from catalog_io import read_jsonl, write_jsonl


ROOT = Path(__file__).resolve().parents[1]
REVISION = "14ebd68d2a2c34367d41020b62ee60b7504725fb"
SPLITS = ("train", "val_seen", "val_unseen", "test_seen", "test_unseen")


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def normalize_image_path(value):
    if not isinstance(value, str):
        raise ValueError("Image path must be a string")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or len(path.parts) != 2 or path.parts[0] != "images":
        raise ValueError("Invalid PAMELA image path")
    return str(path)


def build_ratings(split_tables, images, table_hashes):
    if set(split_tables) - set(SPLITS):
        raise ValueError("Unknown official split")
    families, image_rows, participant_counts = {}, {}, collections.defaultdict(collections.Counter)
    split_users, split_images, score_bounds = {}, {}, {}
    seen_pairs = set()
    repeat_observations = 0
    source_rows = 0
    null_style_rows = 0
    for split in SPLITS:
        if split not in split_tables:
            continue
        source_sha = table_hashes[split]
        if not re.fullmatch(r"[0-9a-f]{64}", source_sha):
            raise ValueError("Invalid source annotation hash")
        output, users, image_ids, scores = [], set(), set(), []
        for index, row in enumerate(split_tables[split]):
            path = normalize_image_path(row["image_path"])
            if path not in images:
                raise ValueError("Image is absent from the verified corpus: " + path)
            iid, participant, score = row["image_id"], row["participant_id"], row["original_score"]
            if isinstance(iid, bool) or not isinstance(iid, int) or not isinstance(participant, str) or not participant:
                raise ValueError("Invalid image or participant identifier")
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not math.isfinite(score) or not 1 <= score <= 5:
                raise ValueError("Invalid original continuous rating; source rows were not replaced")
            metadata = row["image_metadata"]
            if not isinstance(metadata, dict):
                raise ValueError("Missing source image metadata")
            # Art prompts are publisher-declared derivatives of LAPIS, which is
            # reference-only in this corpus. Keep a pointer/hash without copying
            # that text into the new training inputs.
            image_metadata = {k: v for k, v in metadata.items() if not (metadata.get("type") == "Art" and k == "prompt")}
            image = {"image_id": iid, "image_path": path, "metadata": image_metadata,
                     "material": {k: images[path][k] for k in ("source_path", "sha256", "archive", "member", "role", "pixel_sha") if k in images[path]},
                     "material_state": "github_verified"}
            if metadata.get("type") == "Art":
                image["prompt_reference"] = {"source_field": "/image_metadata/prompt",
                    "value_sha256": hashlib.sha256(encoded(metadata.get("prompt")).encode()).hexdigest(),
                    "hash_format": "canonical_json_utf8", "publisher_declared_origin": "LAPIS-derived Art prompt pool",
                    "usage": "source_reference_only_not_exported_as_training_text"}
            if iid in image_rows and image_rows[iid] != image:
                raise ValueError("Conflicting source image identity or metadata")
            image_rows[iid] = image
            sample_id = "pamela-rating-" + hashlib.sha256(encoded([source_sha, index]).encode()).hexdigest()[:24]
            output.append({"sample_id": sample_id, "participant_id": participant, "image_id": iid,
                           "original_score": score, "quality_label": row["quality_label"],
                           "source_split": split, "source_row": index})
            pair = (split, iid, participant)
            repeat_observations += pair in seen_pairs
            seen_pairs.add(pair)
            participant_counts[participant][split] += 1
            users.add(participant)
            image_ids.add(iid)
            scores.append(score)
            source_rows += 1
            null_style_rows += metadata.get("style") is None
        families["ratings-" + split] = output
        split_users[split], split_images[split] = users, image_ids
        score_bounds[split] = {"min": min(scores) if scores else None, "max": max(scores) if scores else None}
    training_users, training_images = split_users.get("train", set()), split_images.get("train", set())
    protocol = {}
    for split in ("val_seen", "test_seen"):
        protocol[split] = {"users_absent_from_train": len(split_users.get(split, set()) - training_users),
                           "image_ids_shared_with_train": len(split_images.get(split, set()) & training_images)}
    for split in ("val_unseen", "test_unseen"):
        protocol[split] = {"users_shared_with_train": len(split_users.get(split, set()) & training_users)}
    if "train" in split_tables and any(n for fields in protocol.values() for n in fields.values()):
        raise ValueError("Official seen/unseen protocol conflicts with the source records")
    families["images"] = [image_rows[iid] for iid in sorted(image_rows)]
    families["participants"] = [{"participant_id": participant, "rating_counts_by_split": dict(counts)}
                                for participant, counts in sorted(participant_counts.items())]
    summary = {"source_rating_rows": source_rows, "rating_samples": source_rows,
               "ratings_by_split": {split: len(rows) for split, rows in split_tables.items()},
               "train_samples": len(families.get("ratings-train", [])),
               "held_out_samples": source_rows - len(families.get("ratings-train", [])),
               "images": len(image_rows), "participants": len(participant_counts),
               "users_by_split": {split: len(users) for split, users in split_users.items()},
               "images_by_split": {split: len(ids) for split, ids in split_images.items()},
               "score_bounds": score_bounds, "source_protocol_checks": protocol,
               "repeated_split_image_participant_observations_retained": repeat_observations,
               "null_style_rating_rows": null_style_rows,
               "null_style_images": sum(r["metadata"].get("style") is None for r in image_rows.values()),
               "art_prompts_retained_as_source_references": sum("prompt_reference" in r for r in image_rows.values()),
               "official_splits_preserved": True, "individual_scores_preserved": True,
               "demographics_exported": False}
    return families, summary


def verified_output(base, entry):
    path = (base / entry["path"]).resolve()
    if not path.is_relative_to(base.resolve()) or path.stat().st_size != entry["bytes"] or digest(path) != entry["sha256"]:
        raise ValueError("Output checksum or path mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-cache", required=True, type=Path)
    parser.add_argument("--source-revision", default=REVISION)
    parser.add_argument("--catalog", type=Path, default=ROOT / "catalog/aesthetics/personalized-ratings/pamela.jsonl")
    parser.add_argument("--output", type=Path, default=ROOT / "catalog/distilled/pamela")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.source_revision):
        raise ValueError("An immutable source revision is required")
    if (args.metadata_cache / "revision.txt").read_text().strip() != args.source_revision:
        raise ValueError("Metadata cache revision differs from the requested source revision")
    images, metadata = {}, {}
    for row in read_jsonl(args.catalog):
        for asset in row["assets"]:
            target = images if asset["role"] == "image" else metadata
            name = asset["source_path"]
            if name in target and target[name] != asset:
                raise ValueError("Conflicting source path in corpus catalog")
            target[name] = asset
    names = ["annotations/pamela_" + split + ".json" for split in SPLITS] + ["README.md"]
    for name in names:
        path = args.metadata_cache / name
        if digest(path) != metadata[name]["sha256"] or path.stat().st_size != metadata[name]["bytes"]:
            raise ValueError("Cached annotation differs from the original archive: " + name)
    inputs = {"catalog": digest(args.catalog), "builder": digest(Path(__file__)), "source_revision": args.source_revision,
              "metadata": {name: metadata[name]["sha256"] for name in names}}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        previous = json.loads((args.output / "manifest.json").read_text())
        if previous["input_fingerprint"] != fingerprint:
            raise ValueError("Inputs changed; use a new output directory to preserve existing samples")
        for family in previous["outputs"]:
            for entry in family["files"]:
                verified_output(args.output, entry)
        print(encoded({"state": "unchanged", "summary": previous["summary"]}))
        return
    tables = {split: json.loads((args.metadata_cache / ("annotations/pamela_" + split + ".json")).read_text()) for split in SPLITS}
    families, summary = build_ratings(tables, images, {split: metadata["annotations/pamela_" + split + ".json"]["sha256"] for split in SPLITS})
    readme = (args.metadata_cache / "README.md").read_text()
    license_start, license_end = readme.index("**Dataset license.**"), readme.index("**Personal data.**")
    notice = ("PAMELA — source licensing notice\nhttps://huggingface.co/datasets/pamela-dataset/pamela/tree/" + args.source_revision + "\n\n" + readme[license_start:license_end]).rstrip() + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    estimated = sum(len((encoded(row) + "\n").encode()) for rows in families.values() for row in rows)
    if shutil.disk_usage(args.output.parent).free < 6 * 1024 ** 3 + estimated + 65536:
        raise RuntimeError("Cloud free-disk reserve reached")
    with tempfile.TemporaryDirectory(prefix=".pamela-build-", dir=args.output.parent) as directory:
        stage = Path(directory) / "verified"
        stage.mkdir()
        outputs = []
        for name, rows in families.items():
            path = stage / (name + ".jsonl")
            write_jsonl(path, (encoded(row) for row in rows))
            index = path.with_suffix(".index.json")
            paths = [index] + [stage / p["path"] for p in json.loads(index.read_text())["parts"]] if index.exists() else [path]
            outputs.append({"name": name, "logical_path": path.name, "rows": len(rows),
                            "files": [{"path": p.name, "bytes": p.stat().st_size, "sha256": digest(p)} for p in paths]})
        (stage / "SOURCE_LICENSE.txt").write_text(notice, encoding="utf-8")
        outputs.append({"name": "source_license_notice", "rows": None,
                        "files": [{"path": "SOURCE_LICENSE.txt", "bytes": (stage / "SOURCE_LICENSE.txt").stat().st_size,
                                   "sha256": digest(stage / "SOURCE_LICENSE.txt")}]})
        manifest = {"state": "individual_rating_samples_prepared", "input_fingerprint": fingerprint, "inputs": inputs,
                    "source": {"repo": "pamela-dataset/pamela", "revision": args.source_revision,
                               "annotation_origin": "Publisher-released human participant ratings of generated images",
                               "annotation_license": "CC-BY-4.0", "image_license_scope": "CC-BY-4.0 with upstream generator-output conditions retained",
                               "tables": {split: {"path": "annotations/pamela_" + split + ".json",
                                          "sha256": metadata["annotations/pamela_" + split + ".json"]["sha256"],
                                          "archive": metadata["annotations/pamela_" + split + ".json"]["archive"],
                                          "member": metadata["annotations/pamela_" + split + ".json"]["member"]} for split in SPLITS}},
                    "publisher_declared_scale": {"ratings": 69904, "images": 5077, "participants": 199},
                    "summary": summary, "outputs": outputs, "raw_material_counters_advanced": False,
                    "model_training": "not_performed", "human_visual_review": "not_performed",
                    "limitations": ["One record is one original rating, not a derived pairwise vote or a newly collected annotation.",
                        "Participant IDs remain dataset-local pseudonyms. Demographics are referenced in the original source and not copied into these targets.",
                        "Scores and ordinal labels are preserved without normalization or aggregation into a universal aesthetic target.",
                        "Seen/unseen and train/validation/test source splits are retained; held-out rows are not promoted to training.",
                        "The publisher traces Art prompts to LAPIS, an existing reference-only source. Art prompt text is not copied into training inputs; its original field and content hash remain traceable through each rating row.",
                        "Images are generated content; annotation rights do not remove the source generator-output conditions."]}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(args.output)
    print(encoded({"state": "individual_rating_samples_prepared", "summary": summary}))


if __name__ == "__main__":
    main()
