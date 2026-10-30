#!/usr/bin/env python3
"""Project fixed-revision Rapidata vote subsets without claiming image availability."""
import argparse
import collections
import hashlib
import json
import math
import shutil
import tempfile
from pathlib import Path

from distill_pamela import digest, encoded, verified_output

ROOT = Path(__file__).resolve().parents[1]
CRITERIA = ("style_preference", "visual_coherence", "text_image_alignment")


def verify_source_object(data, source):
    if len(data) != source['bytes'] or hashlib.sha256(data).hexdigest() != source['sha256']:
        raise ValueError('Source annotation checksum mismatch')
    if source.get('lfs_sha256'):
        if not source['path'].endswith('.json') or source['lfs_sha256'] != source['sha256']:
            raise ValueError('LFS JSON payload differs from the publisher SHA-256')
        pointer = ('version https://git-lfs.github.com/spec/v1\n'
                   'oid sha256:' + source['lfs_sha256'] + '\nsize ' + str(len(data)) + '\n').encode()
        expected = hashlib.sha1(b'blob ' + str(len(pointer)).encode() + b'\0' + pointer).hexdigest()
    else:
        expected = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
    if expected != source['git_blob']:
        raise ValueError('Source differs from the pinned Git object')


def winner_indices(values):
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values):
        return None
    return [i for i, value in enumerate(values) if value == max(values)]


def project_votes(document, source):
    criterion = source["criterion"]
    if criterion not in CRITERIA or not isinstance(document.get("results"), list):
        raise ValueError("Unknown criterion or unsupported annotation schema")
    records, pairs, filenames = [], set(), set()
    totals = {"relations": 0, "original_vote_observations": 0, "raw_count_ties": 0,
              "raw_vs_weighted_winner_set_differences": 0}
    for index, row in enumerate(document["results"]):
        counts = row["aggregatedResults"]
        if not isinstance(counts, dict) or len(counts) != 2 or any(not isinstance(k, str) or not k for k in counts):
            raise ValueError("An annotation must identify exactly two image keys")
        keys = sorted(counts)
        values = [counts[k] for k in keys]
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in values):
            raise ValueError("Invalid original vote count")
        details = row["detailedResults"]
        if not isinstance(details, list) or collections.Counter(v["votedFor"] for v in details) != collections.Counter(counts):
            raise ValueError("Detailed votes do not match the original aggregate counts")
        if any(v["votedFor"] not in keys for v in details):
            raise ValueError("A vote references an unknown image")
        pair_id = "rapidata-pair-" + hashlib.sha256(encoded(keys).encode()).hexdigest()[:24]
        record_id = "rapidata-record-" + hashlib.sha256(encoded([source["source_id"], index]).encode()).hexdigest()[:24]
        scores, score_present = [], []
        for vote in details:
            user = vote.get("userDetails")
            has_score = isinstance(user, dict) and "userScore" in user
            if has_score and user["userScore"] is not None and (isinstance(user["userScore"], bool)
                    or not isinstance(user["userScore"], (int, float)) or not math.isfinite(user["userScore"])):
                raise ValueError("Invalid publisher userScore")
            score_present.append(has_score)
            scores.append(user["userScore"] if has_score else None)
        record = {"record_id": record_id, "source_file_id": source["source_id"], "source_row": index,
                  "criterion": criterion, "pair_id": pair_id, "image_keys": keys, "raw_vote_counts": values,
                  "vote_choices": [keys.index(v["votedFor"]) for v in details],
                  "vote_user_scores": scores, "vote_user_score_present": score_present,
                  "raw_count_winner_indices": winner_indices(values),
                  "media_verified": False, "eligible_for_training": False}
        for original, projected in (("aggregatedResultsRatios", "publisher_raw_ratios"),
                ("summedUserScores", "publisher_weight_sums"), ("summedUserScoresRatios", "publisher_weight_ratios")):
            if original not in row:
                continue
            value = row[original]
            if value is None:
                record[projected] = None
            elif isinstance(value, dict) and set(value) == set(keys):
                if any(v is not None and (isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)) for v in value.values()):
                    raise ValueError("Invalid publisher aggregate value")
                record[projected] = [value[k] for k in keys]
            else:
                raise ValueError("Publisher aggregate image keys differ from the source pair")
        if "prompt" in row:
            record["prompt"] = row["prompt"]
        if isinstance(record.get("publisher_weight_sums"), list):
            record["publisher_weight_winner_indices"] = winner_indices(record["publisher_weight_sums"])
            if record["publisher_weight_winner_indices"] is not None:
                totals["raw_vs_weighted_winner_set_differences"] += record["publisher_weight_winner_indices"] != record["raw_count_winner_indices"]
        totals["relations"] += 1
        totals["original_vote_observations"] += len(details)
        totals["raw_count_ties"] += len(record["raw_count_winner_indices"]) == 2
        pairs.add(pair_id)
        filenames.update(keys)
        records.append(record)
    totals["distinct_visual_pair_keys"] = len(pairs)
    return records, totals, filenames


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata-cache", type=Path, required=True)
    parser.add_argument("--batch-spec", type=Path, default=ROOT / "intake/discovery/20261026-rapidata-annotation-batch-001.json")
    parser.add_argument("--output", type=Path, default=ROOT / "catalog/distilled/rapidata/batch-001")
    args = parser.parse_args()
    # Preserve exact fingerprints and offline reproducibility of existing v1 batches.
    legacy = Path(__file__).with_name('distill_rapidata_v1.py')
    if args.output.exists() and legacy.exists():
        previous = json.loads((args.output / 'manifest.json').read_text())
        if previous.get('inputs', {}).get('builder') == digest(legacy):
            from distill_rapidata_v1 import main as legacy_main
            legacy_main()
            return
    spec = json.loads(args.batch_spec.read_text())
    if spec["new_metadata_bytes"] + spec["reserved_packaging_bytes"] > spec["conservative_metadata_ceiling_from_last_verified_queue_bytes"]:
        raise ValueError("New metadata exceeds the conservative cached-annotation allowance")
    plan_path = ROOT / "catalog/source-expansion-20261026.json"
    qualified = {s["repo"]: s for s in json.loads(plan_path.read_text())["priority_sources"] if s.get("criterion") in CRITERIA}

    def cached(name):
        path = (args.metadata_cache / name).resolve()
        if not path.is_relative_to(args.metadata_cache.resolve()):
            raise ValueError("Invalid cache path")
        return path

    license_path = cached(spec["license_text"]["cache_file"])
    if digest(license_path) != spec["license_text"]["sha256"]:
        raise ValueError("CDLA license checksum mismatch")
    sources, seen = [], set()
    for entry in spec["sources"]:
        q = qualified[entry["repo"]]
        if (q["revision"] != entry["revision"] or q["criterion"] != entry["criterion"]
                or q["data_license"].lower() != "cdla-permissive-2.0"
                or entry["path"] not in q["preferred_input_files"]["criterion_annotations"]):
            raise ValueError("Source version, criterion, file or data license is not qualified")
        identity = (entry["repo"], entry["revision"], entry["path"], entry["sha256"])
        if identity in seen:
            raise ValueError("Duplicate source snapshot in annotation batch")
        seen.add(identity)
        path = cached(entry["cache_file"])
        data = path.read_bytes()
        verify_source_object(data, entry)
        sources.append({**entry, "source_id": "rapidata-source-" + hashlib.sha256(encoded(identity).encode()).hexdigest()[:24]})
    if sum(s["bytes"] for s in sources) != spec["new_metadata_bytes"]:
        raise ValueError("Source batch byte total differs")
    inputs = {"batch_spec": digest(args.batch_spec), "builder": digest(Path(__file__)),
              "helper": digest(Path(__file__).with_name("distill_pamela.py")),
              "qualified_source_pins": {s["repo"]: {k: qualified[s["repo"]][k] for k in ("revision", "criterion", "data_license")} for s in sources},
              "source_hashes": {s["source_id"]: s["sha256"] for s in sources}, "license": spec["license_text"]["sha256"]}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        previous = json.loads((args.output / "manifest.json").read_text())
        if previous["input_fingerprint"] != fingerprint:
            raise ValueError("Inputs changed; use a new output directory")
        for entry in previous["outputs"]:
            verified_output(args.output, entry)
        print(encoded({"state": "unchanged", "summary": previous["summary"]}))
        return
    families = {c: [] for c in CRITERIA}
    stats = {c: collections.Counter() for c in CRITERIA}
    pairs, image_names = set(), set()
    for source in sources:
        document = json.loads(cached(source["cache_file"]).read_text())
        rows, counts, names = project_votes(document, source)
        source["publisher_file_info"] = document.get("info")
        families[source["criterion"]].extend(rows)
        stats[source["criterion"]].update(counts)
        image_names.update(names)
        pairs.update(r["pair_id"] for r in rows)
    for criterion in CRITERIA:
        stats[criterion]["distinct_visual_pair_keys"] = len({r["pair_id"] for r in families[criterion]})
    summary = {"criterion_relations": sum(len(rows) for rows in families.values()),
        "original_vote_observations": sum(s["original_vote_observations"] for s in stats.values()),
        "distinct_visual_pair_keys": len(pairs), "image_filename_references": len(image_names),
        "source_annotation_files": len(sources), "per_criterion": {c: dict(s) for c, s in stats.items()},
        "verified_raw_images_added": 0, "training_eligible_relations": 0}
    families["image-references"] = [{"image_key": name, "media_verified": False, "material_state": "not_collected"} for name in sorted(image_names)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    estimated = sum(len((encoded(r) + "\n").encode()) for rows in families.values() for r in rows)
    if shutil.disk_usage(args.output.parent).free < 6 * 1024 ** 3 + estimated + 65536:
        raise RuntimeError("Cloud free-disk reserve reached")
    with tempfile.TemporaryDirectory(prefix=".rapidata-", dir=args.output.parent) as directory:
        stage = Path(directory) / "verified"
        stage.mkdir()
        outputs = []
        for name, rows in families.items():
            path = stage / (name + ".jsonl")
            path.write_text("".join(encoded(row) + "\n" for row in rows), encoding="utf-8")
            outputs.append({"path": path.name, "rows": len(rows), "bytes": path.stat().st_size, "sha256": digest(path)})
        license_copy = stage / "CDLA-Permissive-2.0.txt"
        license_copy.write_bytes(license_path.read_bytes())
        outputs.append({"path": license_copy.name, "rows": None, "bytes": license_copy.stat().st_size, "sha256": digest(license_copy)})
        manifest = {"state": "annotation_subset_prepared_media_unavailable", "input_fingerprint": fingerprint,
            "inputs": inputs, "sources": sources, "summary": summary, "outputs": outputs,
            "data_license": "CDLA-Permissive-2.0", "raw_metadata_archived_to_user_release": False,
            "raw_material_counters_advanced": False, "model_training": "not_performed",
            "limitations": ["This is a bounded raw-annotation subset, not complete coverage of the published Parquet datasets.",
                "Criterion-specific observations remain separate even when their logical image pair keys match.",
                "Images and their content hashes have not been collected or verified; no row is eligible for training yet.",
                "Raw vote counts, publisher rounded ratios/weight sums and each detailed vote are retained separately without reweighting.",
                "userScore is retained as the publisher field, not renamed as an aesthetic rating; individual voter identities are not available.",
                "Country/language metadata is left in the source; detailed-vote indices retain traceability without copying those attributes.",
                "Missing source prompts and null fields stay distinct; no prompt is borrowed from another criterion.",
                "Raw-file to official Parquet row/split mapping and cross-source overlap still need verification before corpus promotion."]}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(args.output)
    print(encoded({"state": "annotation_subset_prepared_media_unavailable", "summary": summary}))


if __name__ == "__main__":
    main()
