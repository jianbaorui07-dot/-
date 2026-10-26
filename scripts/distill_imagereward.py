#!/usr/bin/env python3
"""Derive source-split-aware rank relations using only formally archived images."""
import argparse
import collections
import hashlib
import itertools
import json
import shutil
import tempfile
from pathlib import Path, PurePosixPath

import pyarrow.parquet as pq
from catalog_io import read_jsonl
from distill_pamela import digest, encoded, verified_output


ROOT = Path(__file__).resolve().parents[1]
REVISION = "c493721e19e296eb615420036f2a2eed08412bb4"
SPLITS = ("train", "validation", "test")


def image_key(path, split):
    parts = PurePosixPath(path).parts
    if len(parts) != 4 or parts[:2] != ("images", split) or ".." in parts:
        raise ValueError("Image path differs from the official split")
    return "/".join(parts[-2:])


def same_visual(a, b):
    return a["sha256"] == b["sha256"] or bool(a.get("pixel_sha") and a["pixel_sha"] == b.get("pixel_sha"))


def require_formal_package(asset, package):
    if (package.get("archive") != asset["archive"] or package.get("storage") not in ("git_chunks", "github_release")
            or package.get("uploaded") is False):
        raise ValueError("Image package is not a formally archived material package")


def build_relations(tables, verified_images, table_hashes):
    groups = collections.defaultdict(list)
    all_paths, selected, seen_images = set(), {}, set()
    for split, rows in tables.items():
        if split not in SPLITS:
            raise ValueError("Unknown official split")
        for index, row in enumerate(rows):
            if not isinstance(row["prompt_id"], str) or not row["prompt_id"]:
                raise ValueError("Missing source prompt identifier")
            iid = image_key(row["image_path"], split)
            if iid in all_paths:
                raise ValueError("Ambiguous source image path")
            all_paths.add(iid)
            groups[(split, row["prompt_id"])].append((index, iid, row))
            if iid in verified_images:
                selected[iid] = {"image_id": iid, "source_split": split, "source_row": index,
                    "annotation": row, "material": verified_images[iid], "material_state": "github_verified"}
    if set(selected) != set(verified_images):
        raise ValueError("A formally archived image lacks a source annotation")
    contexts, preferences, ties, excluded = [], [], [], []
    for (split, prompt), source_rows in sorted(groups.items()):
        available = [(i, iid, row) for i, iid, row in source_rows if iid in selected]
        if not available:
            continue
        expected = source_rows[0][2]["image_amount_in_total"]
        if (not isinstance(expected, int) or isinstance(expected, bool) or expected != len(source_rows)
                or any(row["image_amount_in_total"] != expected or row["prompt"] != source_rows[0][2]["prompt"]
                       or row["classification"] != source_rows[0][2]["classification"] for _, _, row in source_rows)):
            raise ValueError("Inconsistent full source ranking panel")
        if any(isinstance(row["rank"], bool) or not isinstance(row["rank"], int) or row["rank"] < 1 for _, _, row in source_rows):
            raise ValueError("Invalid source ordinal rank")
        context_id = "imagereward-context-" + hashlib.sha256(encoded([table_hashes[split], prompt]).encode()).hexdigest()[:24]
        contexts.append({"context_id": context_id, "source_split": split, "prompt_id": prompt,
            "prompt": source_rows[0][2]["prompt"], "classification": source_rows[0][2]["classification"],
            "published_panel_images": expected, "archived_panel_images": len(available),
            "source_rank_values": sorted({row["rank"] for _, _, row in source_rows}),
            "panel_complete": len(available) == expected})
        for a, b in itertools.combinations(available, 2):
            common = {"context_id": context_id, "source_split": split, "prompt_id": prompt,
                      "usage": "training" if split == "train" else "held_out_evaluation"}
            if same_visual(verified_images[a[1]], verified_images[b[1]]):
                excluded.append({**common, "image_ids": [a[1], b[1]], "source_rows": [a[0], b[0]],
                                 "reason": "same_exact_or_normalized_visual_input", "ranks": [a[2]["rank"], b[2]["rank"]]})
                continue
            if a[2]["rank"] == b[2]["rank"]:
                ties.append({**common, "image_ids": [a[1], b[1]], "rank": a[2]["rank"], "source_rows": [a[0], b[0]]})
                continue
            chosen, rejected = (a, b) if a[2]["rank"] < b[2]["rank"] else (b, a)
            preferences.append({**common,
                "sample_id": "imagereward-pair-" + hashlib.sha256(encoded([table_hashes[split], chosen[0], rejected[0]]).encode()).hexdigest()[:24],
                "chosen_image_id": chosen[1], "rejected_image_id": rejected[1],
                "chosen_rank": chosen[2]["rank"], "rejected_rank": rejected[2]["rank"],
                "source_rows": [chosen[0], rejected[0]]})
        seen_images.update(iid for _, iid, _ in available)
    assert seen_images == set(verified_images)
    families = {"preferences": preferences, "ties": ties, "excluded-self-comparisons": excluded,
                "contexts": contexts, "images": [selected[iid] for iid in sorted(selected)]}
    summary = {"source_metadata_rows": sum(len(r) for r in tables.values()),
        "archived_image_references": len(selected), "unique_archived_image_contents": len({a["sha256"] for a in verified_images.values()}),
        "context_panels": len(contexts), "complete_context_panels": sum(r["panel_complete"] for r in contexts),
        "partial_context_panels": sum(not r["panel_complete"] for r in contexts),
        "panels_with_source_ranks_above_image_count": sum(max(r["source_rank_values"]) > r["published_panel_images"] for r in contexts),
        "strict_preference_relations": len(preferences), "tied_relations": len(ties), "excluded_self_comparisons": len(excluded),
        "training_preference_relations": sum(r["source_split"] == "train" for r in preferences),
        "held_out_preference_relations": sum(r["source_split"] != "train" for r in preferences),
        "image_references_by_split": dict(collections.Counter(r["source_split"] for r in selected.values())),
        "pending_image_references_promoted": 0, "official_splits_preserved": True}
    return families, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "catalog/distilled/imagereward")
    args = parser.parse_args()
    cat = ROOT / "catalog/aesthetics/text-image-preferences/imagereward.jsonl"
    summary_path = ROOT / "catalog/pending/derived/imagereward-summary.json"
    evidence_path = ROOT / "intake/discovery/20261026-imagereward-rank-evidence.json"
    source = json.loads(summary_path.read_text())
    if source["annotation_source_revision"] != REVISION or (args.metadata_cache / "revision.txt").read_text().strip() != REVISION:
        raise ValueError("Unexpected source revision")
    evidence = json.loads(evidence_path.read_text())
    if evidence["rank_direction"] != "lower_rank_is_preferred":
        raise ValueError("Source rank direction requires review")
    if digest(args.metadata_cache / "LICENSE.txt") != evidence["license_text"]["sha256"]:
        raise ValueError("Source license text checksum mismatch")
    images, readme_ref = {}, None
    for row in read_jsonl(cat):
        for asset in row["assets"]:
            if asset["role"] == "image":
                package_path = ROOT / "catalog/packages" / (asset["archive"] + ".json")
                if not package_path.is_file():
                    raise ValueError("Image archive is absent from the formal package catalog")
                require_formal_package(asset, json.loads(package_path.read_text()))
                name = asset["source_path"]
                if name in images and images[name] != asset:
                    raise ValueError("Conflicting formal image path")
                images[name] = asset
            elif asset["source_path"] == "README.md":
                readme_ref = asset
    if not readme_ref or digest(args.metadata_cache / "README.md") != readme_ref["sha256"]:
        raise ValueError("Source README differs from its archived SHA")
    table_hashes = {split: source["table_sha256"]["metadata-" + split + ".parquet"] for split in SPLITS}
    for split in SPLITS:
        if digest(args.metadata_cache / ("metadata-" + split + ".parquet")) != table_hashes[split]:
            raise ValueError("Source metadata checksum mismatch")
    inputs = {"catalog": digest(cat), "builder": digest(Path(__file__)), "helper": digest(Path(__file__).with_name("distill_pamela.py")),
              "source_summary": digest(summary_path), "rank_evidence": digest(evidence_path), "table_hashes": table_hashes,
              "readme": readme_ref["sha256"], "revision": REVISION}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved = json.loads((args.output / "manifest.json").read_text())
        if saved["input_fingerprint"] != fingerprint:
            raise ValueError("Inputs changed; use a new output directory")
        for item in saved["outputs"]:
            verified_output(args.output, item)
        print(encoded({"state": "unchanged", "summary": saved["summary"]}))
        return
    tables = {split: pq.read_table(args.metadata_cache / ("metadata-" + split + ".parquet")).to_pylist() for split in SPLITS}
    families, summary = build_relations(tables, images, table_hashes)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    estimated = sum(len((encoded(r) + "\n").encode()) for rows in families.values() for r in rows)
    if shutil.disk_usage(args.output.parent).free < 6 * 1024 ** 3 + estimated + 65536:
        raise RuntimeError("Cloud free-disk reserve reached")
    with tempfile.TemporaryDirectory(prefix=".imagereward-", dir=args.output.parent) as directory:
        stage = Path(directory) / "verified"
        stage.mkdir()
        outputs = []
        for name, rows in families.items():
            path = stage / (name + ".jsonl")
            path.write_text("".join(encoded(r) + "\n" for r in rows), encoding="utf-8")
            outputs.append({"path": path.name, "rows": len(rows), "bytes": path.stat().st_size, "sha256": digest(path)})
        license_path = stage / "SOURCE_LICENSE.txt"
        license_path.write_bytes((args.metadata_cache / "LICENSE.txt").read_bytes())
        outputs.append({"path": license_path.name, "rows": None, "bytes": license_path.stat().st_size, "sha256": digest(license_path)})
        manifest = {"state": "source_rank_relations_prepared", "input_fingerprint": fingerprint, "inputs": inputs,
            "source": {"repo": "zai-org/ImageRewardDB", "revision": REVISION, "data_license": "Apache-2.0 as explicitly declared in the dataset card",
                       "image_origin": "DiffusionDB", "annotation_table_archival_state": "Original tables remain in the historical pending queue; independently reverified metadata is used without promoting that queue.",
                       "annotation_origin": "Publisher expert-comparison ranks and scalar ratings; no individual evaluator IDs provided"},
            "summary": summary, "outputs": outputs, "raw_material_counters_advanced": False, "model_training": "not_performed",
            "limitations": ["Derived relations share original rank panels and are not new independent human votes.",
                "Only images referenced by the formal package catalog are eligible; historical pending images remain excluded.",
                "Partial source panels stay marked partial; no absent image or rating is synthesized.",
                "Original ordinal ranks can be nonconsecutive or exceed the current image count; their publisher-defined relative order is retained without renumbering.",
                "Official test/validation relations remain held-out evaluation, not training targets.",
                "Exact/pixel-equivalent self-comparisons are excluded while all original image/rating references and tied ranks remain traceable."]}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(args.output)
    print(encoded({"state": "source_rank_relations_prepared", "summary": summary}))


if __name__ == "__main__":
    main()
