#!/usr/bin/env python3
"""Link verified LICA assets into design-level records, retaining publisher notes."""
import argparse
import collections
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import collect


def design_features(layout):
    components = layout.get("components", [])
    colors, fonts = set(), set()
    types = collections.Counter()
    text_elements = []
    for component in components:
        kind = component.get("type", "UNKNOWN")
        types[kind] += 1
        for key in ("color", "background", "backgroundColor", "borderColor"):
            if isinstance(component.get(key), str):
                colors.add(component[key])
        if component.get("fontFamily"):
            fonts.add(component["fontFamily"])
        if kind == "TEXT":
            text_elements.append({k: component[k] for k in
                ("text", "left", "top", "width", "height", "fontSize", "fontFamily", "fontWeight", "textAlign", "lineHeight", "letterSpacing")
                if k in component})
    if isinstance(layout.get("background"), str):
        colors.add(layout["background"])
    return {"component_counts": dict(types), "font_families": sorted(fonts),
            "specified_colors": sorted(colors), "text_elements": text_elements}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=collect.CAT / "derived")
    args = parser.parse_args()
    source = next(s for s in json.loads((collect.ROOT / "intake/sources.json").read_text()) if s["id"] == "lica")
    catalog = collect.CAT / source["category"] / "lica.jsonl"
    assets = {}
    for line in catalog.read_text().splitlines():
        record = json.loads(line)
        for asset in record["assets"]:
            assets[asset["source_path"]] = asset

    rows, missing = [], []
    with collect.RangeFile(source["url"]) as reader, zipfile.ZipFile(reader) as archive:
        def verified(path):
            data = archive.read(path)
            if hashlib.sha256(data).hexdigest() != assets[path]["sha256"]:
                raise ValueError("Upstream content differs from archived bytes: " + path)
            return data

        metadata = list(csv.DictReader(io.StringIO(verified("lica-data/metadata.csv").decode("utf-8-sig"))))
        for meta in metadata:
            template, identity = meta["template_id"], meta["layout_id"]
            paths = {"layout": f"lica-data/layouts/{template}/{identity}.json",
                     "annotation": f"lica-data/annotations/{template}/{identity}.json"}
            image_prefix = f"lica-data/images/{template}/{identity}."
            images = [p for p in assets if p.startswith(image_prefix)]
            if any(p not in assets for p in paths.values()) or not images:
                missing.append(identity)
                continue
            layout = json.loads(verified(paths["layout"]))
            annotation = json.loads(verified(paths["annotation"]))
            refs = {kind: {k: assets[path][k] for k in ("source_path", "sha256", "archive", "member", "role")}
                    for kind, path in {**paths, "render": images[0]}.items()}
            rows.append({"source": "lica", "design_id": identity, "template_id": template,
                         "category": meta.get("category"), "width": meta.get("width"), "height": meta.get("height"),
                         "design_intent": annotation.get("user_intent"),
                         "description": annotation.get("description"),
                         "aesthetic_notes": annotation.get("aesthetics"), "tags": annotation.get("tags"),
                         "evidence_type": "publisher_annotations_and_measured_layout_properties",
                         "features": design_features(layout), "assets": refs,
                         "license": source["license"], "source_url": source["source_url"]})
    args.output.mkdir(parents=True, exist_ok=True)
    tmp = args.output / "lica-designs.jsonl.tmp"
    with tmp.open("w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(args.output / "lica-designs.jsonl")
    summary = {"source": "lica", "metadata_designs": len(metadata), "linked_designs": len(rows),
               "missing_design_ids": missing, "categories": dict(collections.Counter(r["category"] for r in rows)),
               "scope": "Structured publisher evidence for retrieval; no model training or inferred aesthetic scores.",
               "updated_at": collect.now()}
    collect.jwrite(args.output / "lica-summary.json", summary)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
