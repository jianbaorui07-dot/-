#!/usr/bin/env python3
"""Index connected prompt/media/template groups without assigning train/test labels."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

from catalog_io import read_jsonl


ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def key(kind, *values):
    return encoded([kind, *values])


def indexed(rows, field):
    result = {row[field]: row for row in rows}
    if None in result or len(result) != len(rows):
        raise ValueError("Missing or duplicate identifier: " + field)
    return result


class Groups:
    def __init__(self):
        self.parents = {}

    def find(self, node):
        self.parents.setdefault(node, node)
        root = node
        while self.parents[root] != root:
            root = self.parents[root]
        while self.parents[node] != node:
            parent = self.parents[node]
            self.parents[node] = root
            node = parent
        return root

    def join(self, a, b):
        a, b = sorted((self.find(a), self.find(b)))
        self.parents[b] = a

    def media(self, node, asset):
        for field in ("sha256", "pixel_sha"):
            value = asset.get(field)
            if not value and field == "pixel_sha":
                continue
            if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
                raise ValueError("Invalid media hash: " + field)
            self.join(node, key(field, value))

    def identifiers(self):
        members = collections.defaultdict(list)
        for node in self.parents:
            members[self.find(node)].append(node)
        return {root: "split-group-" + hashlib.sha256(encoded(sorted(nodes)).encode()).hexdigest()[:24]
                for root, nodes in members.items()}


def build_groups(context_rows, asset_rows, preferences, ties, quarantine,
                 knowledge_rows, design_rows, lica_assets):
    contexts = indexed(context_rows, "context_id")
    prompts = indexed(context_rows, "prompt_id")
    assets = indexed(asset_rows, "asset_id")
    knowledge = indexed(knowledge_rows, "design_id")
    designs = indexed(design_rows, "design_id")
    if set(knowledge) != set(designs):
        raise ValueError("LICA source designs and knowledge samples differ")
    graph = Groups()
    for cid, row in contexts.items():
        node = key("taste-context", cid)
        graph.find(node)
        if row.get("prompt_id_src") not in (None, ""):
            graph.join(node, key("taste-source-prompt", row["track"], row["prompt_id_src"]))
    for aid, row in assets.items():
        graph.media(key("taste-asset", aid), row["material"])

    def link(cid, aid):
        if cid not in contexts or aid not in assets:
            raise ValueError("Unresolved context or asset; split safety cannot be established")
        graph.join(key("taste-context", cid), key("taste-asset", aid))

    for row in preferences:
        link(row["context_id"], row["chosen_asset_id"])
        link(row["context_id"], row["rejected_asset_id"])
    for row in ties:
        for aid in row["asset_ids"]:
            link(row["context_id"], aid)
    quarantined_rows = 0
    for group in quarantine:
        for row in group["original_rows"]:
            if row["prompt_id"] not in prompts:
                raise ValueError("Unresolved quarantined prompt")
            link(prompts[row["prompt_id"]]["context_id"], row["asset_id"])
            quarantined_rows += 1

    for did, row in designs.items():
        node = key("lica-design", did)
        graph.find(node)
        if row.get("template_id") not in (None, ""):
            graph.join(node, key("lica-source-template", row["template_id"]))
        media = row["assets"]["render"]
        original = lica_assets.get(media["source_path"])
        if not original or original["sha256"] != media["sha256"]:
            raise ValueError("LICA canonical-media pointer differs from source catalog")
        if knowledge[did]["inputs"]["media"] != media:
            raise ValueError("LICA knowledge-media pointer differs from source design")
        graph.media(node, original)

    identifiers = graph.identifiers()

    def group_id(node):
        return identifiers[graph.find(node)]

    context_output = [{"context_id": cid, "prompt_id": r["prompt_id"],
                       "prompt_id_src": r.get("prompt_id_src"), "split_group_id": group_id(key("taste-context", cid))}
                      for cid, r in sorted(contexts.items())]
    asset_output = [{"asset_id": aid, "sha256": r["material"]["sha256"],
                     "pixel_sha": r["material"].get("pixel_sha"), "split_group_id": group_id(key("taste-asset", aid))}
                    for aid, r in sorted(assets.items())]
    design_output = [{"design_id": did, "sample_id": knowledge[did]["sample_id"],
                      "template_id": r.get("template_id"), "split_group_id": group_id(key("lica-design", did))}
                     for did, r in sorted(designs.items())]
    statistics = {gid: {"split_group_id": gid, "taste_contexts": 0, "taste_assets": 0,
                        "lica_designs": 0, "preference_relations": 0, "tied_relations": 0,
                        "quarantined_rank_rows": 0} for gid in identifiers.values()}
    for name, rows in (("taste_contexts", context_output), ("taste_assets", asset_output), ("lica_designs", design_output)):
        for row in rows:
            statistics[row["split_group_id"]][name] += 1
    for name, rows in (("preference_relations", preferences), ("tied_relations", ties)):
        for row in rows:
            gid = group_id(key("taste-context", row["context_id"]))
            aid_values = row["asset_ids"] if name == "tied_relations" else [row["chosen_asset_id"], row["rejected_asset_id"]]
            if any(group_id(key("taste-asset", aid)) != gid for aid in aid_values):
                raise ValueError("A training comparison crosses split groups")
            statistics[gid][name] += 1
    for group in quarantine:
        for row in group["original_rows"]:
            cid = prompts[row["prompt_id"]]["context_id"]
            statistics[group_id(key("taste-context", cid))]["quarantined_rank_rows"] += 1
    group_output = [statistics[gid] for gid in sorted(statistics)]
    summary = {"connected_groups": len(group_output), "taste_groups": sum(r["taste_contexts"] > 0 or r["taste_assets"] > 0 for r in group_output),
               "lica_groups": sum(r["lica_designs"] > 0 for r in group_output),
               "cross_source_groups": sum(r["taste_assets"] > 0 and r["lica_designs"] > 0 for r in group_output),
               "taste_contexts": len(context_output), "taste_assets": len(asset_output),
               "lica_designs": len(design_output), "preference_relations_checked": len(preferences),
               "tied_relations_checked": len(ties), "quarantined_rank_rows_grouped": quarantined_rows,
               "split_assigned": False, "quarantined_labels_promoted": False}
    return {"taste-contexts": context_output, "taste-assets": asset_output,
            "lica-designs": design_output, "groups": group_output}, summary


def verified_child(base, entry):
    path = (base / entry["path"]).resolve()
    if not path.is_relative_to(base.resolve()):
        raise ValueError("Invalid manifest path")
    if digest(path) != entry["sha256"] or path.stat().st_size != entry["bytes"]:
        raise ValueError("Manifest checksum mismatch: " + entry["path"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "catalog/distilled")
    parser.add_argument("--lica-designs", type=Path, default=ROOT / "catalog/derived/lica-designs.jsonl")
    parser.add_argument("--lica-catalog", type=Path, default=ROOT / "catalog/graphic-design/layered-layouts/lica.jsonl")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.corpus / "split-groups"
    source_manifest = args.corpus / "manifest.json"
    source = json.loads(source_manifest.read_text())
    for family in source["outputs"]:
        for entry in family["files"]:
            verified_child(args.corpus, entry)
    if digest(args.lica_designs) != source["inputs"]["lica_design_manifest"]:
        raise ValueError("LICA source design manifest changed")
    inputs = {"distilled_manifest": digest(source_manifest), "lica_designs": digest(args.lica_designs),
              "lica_catalog": digest(args.lica_catalog), "builder": digest(Path(__file__))}
    fingerprint = hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if output.exists():
        saved = json.loads((output / "manifest.json").read_text())
        if saved["input_fingerprint"] != fingerprint:
            raise ValueError("Inputs changed; build into a new output directory to preserve existing groups")
        for entry in saved["outputs"]:
            verified_child(output, entry)
        print(encoded({"state": "unchanged", "summary": saved["summary"]}))
        return
    read = lambda relative: list(read_jsonl(args.corpus / relative))
    lica_assets = {}
    for row in read_jsonl(args.lica_catalog):
        for asset in row["assets"]:
            name = asset["source_path"]
            if name in lica_assets and lica_assets[name] != asset:
                raise ValueError("Conflicting LICA source-path metadata")
            lica_assets[name] = asset
    families, summary = build_groups(read("taste/contexts.jsonl"), read("taste/assets.jsonl"),
        read("taste/preferences.jsonl"), read("taste/ties.jsonl"), read("taste/quarantine.jsonl"),
        read("design-knowledge.jsonl"), list(read_jsonl(args.lica_designs)), lica_assets)
    output.parent.mkdir(parents=True, exist_ok=True)
    estimated_bytes = sum(len((encoded(row) + "\n").encode()) for rows in families.values() for row in rows)
    if shutil.disk_usage(output.parent).free < 6 * 1024 ** 3 + estimated_bytes + 65536:
        raise RuntimeError("Cloud free-disk reserve reached")
    with tempfile.TemporaryDirectory(prefix=".split-groups-", dir=output.parent) as directory:
        stage = Path(directory) / "verified"
        stage.mkdir()
        outputs = []
        for name, rows in families.items():
            path = stage / (name + ".jsonl")
            path.write_text("".join(encoded(row) + "\n" for row in rows), encoding="utf-8")
            outputs.append({"path": path.name, "rows": len(rows), "bytes": path.stat().st_size, "sha256": digest(path)})
        manifest = {"version": 1, "state": "split_groups_prepared", "input_fingerprint": fingerprint,
                    "inputs": inputs, "outputs": outputs, "summary": summary,
                    "policy": ["Keep all members of each connected group in one downstream split.",
                        "Connections use original prompts, exact and normalized-pixel hashes, comparisons, and LICA template IDs.",
                        "Quarantined rows only constrain grouping; their preference labels stay quarantined.",
                        "No train/test labels are assigned or official source splits rewritten.",
                        "This conservative index covers the two indexed sources; it does not prove absence of near-duplicates elsewhere."],
                    "model_training": "not_performed", "raw_material_counters_advanced": False}
        (stage / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)
    print(encoded({"state": "split_groups_prepared", "summary": summary}))


if __name__ == "__main__":
    main()
