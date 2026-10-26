#!/usr/bin/env python3
"""Prepare traceable preference/knowledge manifests; this does not train a model."""
import argparse
import collections
import hashlib
import itertools
import json
import math
import re
import shutil
from pathlib import Path

import pyarrow.parquet as pq
import collect
from catalog_io import read_jsonl, write_jsonl


GROUP_KEYS = ("eval_round_stage_id", "dimension", "track", "prompt_id", "evaluator_id")
TOPICS = (
    ("hierarchy", "视觉层级", r"hierarch"),
    ("spacing", "留白与间距", r"white\s*space|negative space|spacing"),
    ("typography", "字体与可读性", r"typograph|legib|readab|sans.serif"),
    ("color", "色彩关系", r"\bcolou?r\b|palette"),
    ("alignment", "对齐与结构", r"align|\bgrid\b|structure"),
    ("contrast", "对比与强调", r"contrast|emphas|focal"),
    ("balance", "均衡与构图", r"balanc|composition|symmetr"),
    ("consistency", "重复与一致性", r"consisten|repetit|cohesi"),
    ("motion", "动效与节奏", r"motion|animation|rhythm|transition"),
)


def digest(path):
    with Path(path).open("rb") as payload:
        return hashlib.file_digest(payload, "sha256").hexdigest()


def identity(prefix, *values):
    payload = json.dumps(values, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return prefix + "-" + hashlib.sha256(payload).hexdigest()[:24]


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    if len(result) != len(rows) or None in result:
        raise ValueError("Missing or duplicate source key: " + key)
    return result


def build_taste(tables, images, snapshot):
    assets = indexed(tables["assets"], "asset_id")
    prompts = indexed(tables["prompts"], "prompt_id")
    evaluators = indexed(tables["evaluators"], "evaluator_id")
    roster = {row["model"] for row in assets.values()}
    image_refs = {}
    for aid, asset in assets.items():
        if asset["image_path"] not in images:
            raise ValueError("Image is absent from verified corpus: " + asset["image_path"])
        image_refs[aid] = images[asset["image_path"]]
    contexts = {pid: {**p, "context_id": identity("taste-context", snapshot, p["track"], p["dimension"], pid)}
                for pid, p in prompts.items()}
    groups = collections.defaultdict(list)
    for index, row in enumerate(tables["rankings"]):
        groups[tuple(row.get(k) for k in GROUP_KEYS)].append((index, row))
    pairs, ties, quarantine = [], [], []
    valid_rank_rows = set()
    group_sizes = collections.Counter()
    for key, rows in groups.items():
        group_sizes[len(rows)] += 1
        group_id = identity("taste-session", snapshot, key)
        reasons = []
        if None in key:
            reasons.append("missing_group_identifier")
        if len(rows) != len(roster):
            reasons.append("panel_size_differs_from_source_model_roster")
        if len({r["asset_id"] for _, r in rows}) != len(rows):
            reasons.append("repeated_asset_in_panel")
        if any(r["asset_id"] not in assets or r["prompt_id"] not in prompts or r["evaluator_id"] not in evaluators for _, r in rows):
            reasons.append("unresolved_foreign_key")
        else:
            models = [assets[r["asset_id"]]["model"] for _, r in rows]
            if len(set(models)) != len(models):
                reasons.append("multiple_images_per_model_ambiguous_session")
            if len({image_refs[r["asset_id"]]["sha256"] for _, r in rows}) != len(rows):
                reasons.append("identical_visual_inputs_in_panel")
            for _, r in rows:
                p, a, e = prompts[r["prompt_id"]], assets[r["asset_id"]], evaluators[r["evaluator_id"]]
                if p["track"] != r["track"] or p["dimension"] != r["dimension"] or a["track"] != r["track"] or r["track"] not in e["tracks"]:
                    reasons.append("inconsistent_track_or_dimension")
        if any(isinstance(r["rank"], bool) or not isinstance(r["rank"], (int, float))
               or not math.isfinite(r["rank"]) or r["rank"] <= 0 for _, r in rows):
            reasons.append("invalid_ordinal_rank")
        if reasons:
            quarantine.append({"source_group_id": group_id, "group": dict(zip(GROUP_KEYS, key)),
                               "reasons": sorted(set(reasons)), "source_rank_rows": [i for i, _ in rows],
                               "original_rows": [r for _, r in rows], "state": "needs_source_review"})
            continue
        valid_rank_rows.update(i for i, _ in rows)
        for (ia, a), (ib, b) in itertools.combinations(sorted(rows, key=lambda row: row[1]["asset_id"]), 2):
            common = {"source_group_id": group_id, "context_id": contexts[a["prompt_id"]]["context_id"],
                      "evaluator_id": a["evaluator_id"], "suggested_split": "unassigned"}
            if a["rank"] == b["rank"]:
                ties.append({**common, "example_id": identity("taste-tie", group_id, a["asset_id"], b["asset_id"]),
                             "asset_ids": [a["asset_id"], b["asset_id"]], "rank": a["rank"], "source_rank_rows": [ia, ib]})
                continue
            (chosen_i, chosen), (rejected_i, rejected) = ((ia, a), (ib, b)) if a["rank"] < b["rank"] else ((ib, b), (ia, a))
            pairs.append({**common, "example_id": identity("taste-pair", group_id, chosen["asset_id"], rejected["asset_id"]),
                          "chosen_asset_id": chosen["asset_id"], "rejected_asset_id": rejected["asset_id"],
                          "chosen_rank": chosen["rank"], "rejected_rank": rejected["rank"],
                          "source_rank_rows": [chosen_i, rejected_i]})
    pairs.sort(key=lambda r: r["example_id"])
    ties.sort(key=lambda r: r["example_id"])
    panels = collections.defaultdict(list)
    for pair in pairs:
        a, b = sorted((pair["chosen_asset_id"], pair["rejected_asset_id"]))
        panels[(pair["context_id"], a, b)].append({"evaluator_id": pair["evaluator_id"], "source_group_id": pair["source_group_id"],
                                               "preferred": "a" if pair["chosen_asset_id"] == a else "b"})
    for tie in ties:
        a, b = tie["asset_ids"]
        panels[(tie["context_id"], a, b)].append({"evaluator_id": tie["evaluator_id"], "source_group_id": tie["source_group_id"], "preferred": "tie"})
    panel_rows = []
    for (ctx, a, b), votes in sorted(panels.items()):
        counts = collections.Counter(v["preferred"] for v in votes)
        panel_rows.append({"context_id": ctx, "asset_a": a, "asset_b": b, "votes_a": counts["a"], "votes_b": counts["b"],
                           "ties": counts["tie"], "ranking_sessions": len(votes),
                           "distinct_evaluators": len({v["evaluator_id"] for v in votes}), "evidence": votes})
    asset_rows = [{**row, "material": image_refs[aid], "material_state": "github_verified"} for aid, row in sorted(assets.items())]
    stats = {"source_rank_rows": len(tables["rankings"]), "ranking_session_groups": len(groups),
             "session_group_sizes": dict(group_sizes), "usable_rank_rows": len(valid_rank_rows),
             "quarantined_session_groups": len(quarantine), "quarantined_rank_rows": sum(len(r["source_rank_rows"]) for r in quarantine),
             "strict_preference_relations": len(pairs), "tied_relations": len(ties), "panel_comparisons": len(panel_rows),
             "panel_comparisons_with_opposing_preferences": sum(r["votes_a"] > 0 and r["votes_b"] > 0 for r in panel_rows),
             "source_image_records": len(asset_rows), "source_evaluators": len(evaluators),
             "criterion_contexts": len({(r["track"], r["dimension"]) for r in tables["rankings"]}),
             "hallucination_rows": len(tables["hallucinations"]),
             "hallucination_value_counts": dict(collections.Counter(str(r["hallucination_value"]) for r in tables["hallucinations"])),
             "hallucination_null_asset_rows": sum(r.get("asset_id") is None for r in tables["hallucinations"]),
             "count_scope": "Pairwise relations derived from the original rankings; these are not additional independent human votes.",
             "split_policy": "Unassigned; group by source prompt and canonical image before downstream train/evaluation splitting."}
    assert stats["usable_rank_rows"] + stats["quarantined_rank_rows"] == stats["source_rank_rows"]
    validate_preferences(pairs, contexts, assets, tables["rankings"], snapshot)
    return {"preferences": pairs, "ties": ties, "quarantine": quarantine, "panels": panel_rows,
            "assets": asset_rows, "contexts": list(contexts.values()), "evaluators": list(evaluators.values()),
            "hallucinations": tables["hallucinations"], "summary": stats}


def validate_preferences(pairs, contexts, assets, rankings, snapshot):
    if len({r["example_id"] for r in pairs}) != len(pairs):
        raise ValueError("Duplicate preference example IDs")
    for pair in pairs:
        indices = pair["source_rank_rows"]
        if len(indices) != 2 or any(not 0 <= i < len(rankings) for i in indices):
            raise ValueError("Invalid source ranking pointers")
        a, b = [rankings[i] for i in indices]
        expected_context = identity("taste-context", snapshot, a["track"], a["dimension"], a["prompt_id"])
        if (any(a[k] != b[k] for k in GROUP_KEYS) or a["rank"] >= b["rank"]
                or pair["source_group_id"] != identity("taste-session", snapshot, tuple(a[k] for k in GROUP_KEYS))
                or pair["context_id"] != expected_context or pair["evaluator_id"] != a["evaluator_id"]
                or pair["chosen_asset_id"] != a["asset_id"] or pair["rejected_asset_id"] != b["asset_id"]
                or pair["chosen_rank"] != a["rank"] or pair["rejected_rank"] != b["rank"]
                or a["asset_id"] not in assets or b["asset_id"] not in assets
                or a["prompt_id"] not in contexts):
            raise ValueError("Preference label or provenance differs from the source ranking")


def build_knowledge(designs):
    if len({r["design_id"] for r in designs}) != len(designs):
        raise ValueError("Duplicate LICA design IDs")
    cards = []
    for row in designs:
        if not row.get("aesthetic_notes") or not row["assets"].get("render"):
            raise ValueError("A source rationale and rendered asset are required")
        cards.append({"sample_id": identity("lica-knowledge", row["design_id"], row["assets"]["annotation"]["sha256"]),
                      "design_id": row["design_id"], "task": "describe_design_aesthetics_from_source_evidence",
                      "inputs": {"media": row["assets"]["render"], "layout": row["assets"]["layout"],
                                 "design_intent": row.get("design_intent"), "measured_features": row["features"]},
                      "target": {"description": row.get("description"), "aesthetic_notes": row["aesthetic_notes"]},
                      "provenance": {"annotation": row["assets"]["annotation"], "source_field": "/aesthetics",
                                     "source_url": row["source_url"], "license": row["license"]},
                      "annotation_origin": "Publisher-provided rationale; human authorship is not established.",
                      "category": row["category"], "suggested_split": "unassigned"})
    patterns = []
    for topic, title, pattern in TOPICS:
        support, examples = [], []
        for row in designs:
            note = row["aesthetic_notes"]
            match = re.search(pattern, note, re.I)
            if not match:
                continue
            support.append(row["design_id"])
            if len(examples) < 3:
                start, end = max(0, match.start() - 100), min(len(note), match.end() + 300)
                examples.append({"design_id": row["design_id"], "quote": note[start:end], "char_start": start, "char_end": end,
                                 "source_field": "/aesthetics", "annotation": row["assets"]["annotation"]})
        if support:
            patterns.append({"topic": topic, "title": title, "supporting_designs": len(support), "design_ids": support,
                             "examples": examples, "status": "publisher_observation_index", "universal_rule": False})
    return cards, patterns


def criteria_from_readme(text, source_ref):
    result = []
    for line_number, line in enumerate(text.splitlines(), 1):
        if not re.match(r"\| `(?:preference|typography|color_harmony|mood_and_color_tone|visual_hierarchy|color_accuracy|spatial_accuracy)`", line):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) != 4:
            continue
        for track, present in zip(("aesthetics", "descriptions"), parts[1:3]):
            if present == "yes":
                result.append({"track": track, "dimension": parts[0].strip("`"), "definition": parts[3],
                               "source_readme": source_ref, "source_line": line_number,
                               "status": "publisher_evaluation_dimension"})
    if len(result) != 9:
        raise ValueError("Expected the nine documented track/dimension contexts")
    return result


def load_source(cache=None, *, allow_restore=True):
    from link_crello import archive_reader, verified_bytes
    catalog = collect.CAT / "aesthetics/designer-preferences/taste.jsonl"
    records = list(read_jsonl(catalog))
    images, metadata = {}, {}
    for record in records:
        for asset in record["assets"]:
            (images if asset["role"] == "image" else metadata)[asset["source_path"]] = asset
    required = [name + ".parquet" for name in ("assets", "prompts", "rankings", "evaluators", "hallucinations")] + ["README.md", "LICENSE"]
    cache = Path(cache) if cache is not None else collect.WORK / "taste-tables"
    cache.mkdir(parents=True, exist_ok=True)
    missing = collections.defaultdict(list)
    for name in required:
        asset = metadata[name]
        if not (cache / name).exists():
            missing[asset["archive"]].append(asset)
        elif digest(cache / name) != asset["sha256"]:
            raise ValueError("Cached metadata checksum mismatch: " + name)
    if missing and not allow_restore:
        names = sorted(a["source_path"] for assets in missing.values() for a in assets)
        raise FileNotFoundError("Verified metadata cache is incomplete: " + ", ".join(names))
    for archive_name, assets in missing.items():
        with archive_reader(archive_name) as archive:
            for asset in assets:
                (cache / asset["source_path"]).write_bytes(verified_bytes(archive, asset))
    tables = {name: pq.read_table(cache / (name + ".parquet")).to_pylist()
              for name in ("assets", "prompts", "rankings", "evaluators", "hallucinations")}
    return tables, images, {name: metadata[name] for name in required}, cache


def save_rows(output, name, rows):
    path = output / (name + ".jsonl")
    write_jsonl(path, (json.dumps(r, ensure_ascii=False) for r in rows))
    index_path = path.with_suffix(".index.json")
    files = [index_path] + [path.parent / p["path"] for p in json.loads(index_path.read_text())["parts"]] if index_path.exists() else [path]
    return {"logical_path": str(path.relative_to(output)), "rows": len(rows),
            "files": [{"path": str(p.relative_to(output)), "bytes": p.stat().st_size, "sha256": digest(p)} for p in files]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=collect.CAT / "distilled")
    parser.add_argument("--metadata-cache", type=Path, help="Existing TASTE tables, README and LICENSE; every file must match its archived SHA-256")
    parser.add_argument("--offline", action="store_true", help="Fail on missing cached metadata without restoring or downloading raw packages")
    args = parser.parse_args()
    tables, images, source_refs, cache = load_source(args.metadata_cache, allow_restore=not args.offline)
    lica_path = collect.CAT / "derived/lica-designs.jsonl"
    inputs = {"taste_tables": {k: a["sha256"] for k, a in source_refs.items()},
              "taste_catalogue": digest(collect.CAT / "aesthetics/designer-preferences/taste.jsonl"),
              "lica_design_manifest": digest(lica_path), "builder": digest(Path(__file__))}
    fingerprint = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    manifest_path = args.output / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text()).get("input_fingerprint") == fingerprint:
        previous = json.loads(manifest_path.read_text())
        for family in previous["outputs"]:
            for f in family["files"]:
                if digest(args.output / f["path"]) != f["sha256"]:
                    raise ValueError("Existing distilled output checksum mismatch")
        notice = previous["license_notice"]
        if digest(args.output / notice["path"]) != notice["sha256"]:
            raise ValueError("Source license notice checksum mismatch")
        print(json.dumps({"state": "unchanged", "summary": previous["taste_summary"]}, ensure_ascii=False))
        return
    if shutil.disk_usage(collect.ROOT).free < 6 * 1024 ** 3:
        raise RuntimeError("Cloud free-disk reserve reached")
    snapshot = inputs["taste_tables"]["rankings.parquet"]
    bundle = build_taste(tables, images, snapshot)
    if tables["rankings"] and not bundle["preferences"] and not bundle["ties"]:
        raise ValueError("All ranking panels require review; existing training data was not replaced")
    designs = list(read_jsonl(lica_path))
    knowledge, patterns = build_knowledge(designs)
    criteria = criteria_from_readme((cache / "README.md").read_text(), source_refs["README.md"])
    outputs = []
    for name in ("preferences", "ties", "quarantine", "panels", "assets", "contexts", "evaluators", "hallucinations"):
        outputs.append(save_rows(args.output, "taste/" + name, bundle[name]))
    outputs += [save_rows(args.output, "design-knowledge", knowledge), save_rows(args.output, "aesthetic-patterns", patterns),
                save_rows(args.output, "evaluation-criteria", criteria)]
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "taste/LICENSE.source.txt").write_bytes((cache / "LICENSE").read_bytes())
    manifest = {"created_at": collect.now(), "state": "training_data_prepared", "input_fingerprint": fingerprint, "inputs": inputs,
                "source_refs": source_refs, "taste_summary": bundle["summary"], "design_knowledge_samples": len(knowledge),
                "license_notice": {"path": "taste/LICENSE.source.txt", "sha256": digest(args.output / "taste/LICENSE.source.txt")},
                "publisher_pattern_topics": len(patterns), "documented_evaluation_contexts": len(criteria), "outputs": outputs,
                "new_source_material_downloaded": False, "raw_material_counters_advanced": False,
                "model_training": "not_performed", "human_visual_review": "not_performed",
                "limitations": ["Rank-derived pairs are correlated within each original ranking session, not new human annotations.",
                                "Publisher rationale and pattern quotes are separate from designer-panel preference labels.",
                                "No universal aesthetic laws or absent human rationales were generated.",
                                "No train/evaluation partition was assigned; preserve source prompts and canonical-image groups in downstream splitting.",
                                "Hallucination values and null asset references remain unchanged: the archived table includes Major=2 despite the README binary description.",
                                "README examples describe five ranks; the actual archived asset table has four models. Ambiguous sessions are quarantined."]}
    collect.jwrite(manifest_path, manifest)
    print(json.dumps({"state": manifest["state"], "taste": bundle["summary"], "knowledge_samples": len(knowledge),
                      "pattern_topics": len(patterns), "evaluation_contexts": len(criteria)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
