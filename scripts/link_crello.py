#!/usr/bin/env python3
"""Link archived Crello renders/layouts to the original OpenCOLE descriptions."""
import argparse
import collections
import contextlib
import hashlib
import io
import json
import subprocess
import tarfile
import tempfile
from pathlib import Path

import pyarrow.parquet as pq
import collect


@contextlib.contextmanager
def archive_reader(name):
    local = collect.WORK / name
    if local.exists():
        with tarfile.open(local) as archive:
            yield archive
        return
    manifest = json.loads((collect.CAT / "packages" / (name + ".json")).read_text())
    with tempfile.TemporaryFile() as assembled:
        for part in manifest["chunks"]:
            subprocess.run(["git", "cat-file", "blob", part["git_blob"]], cwd=collect.ROOT,
                           stdout=assembled, check=True)
        assembled.seek(0)
        with tarfile.open(fileobj=assembled) as archive:
            yield archive


def verified_bytes(archive, asset):
    data = archive.extractfile(asset["member"]).read()
    if hashlib.sha256(data).hexdigest() != asset["sha256"]:
        raise ValueError("Metadata checksum mismatch: " + asset["source_path"])
    return data


def locator(asset):
    return {k: asset[k] for k in ("source_path", "sha256", "archive", "member", "role")}


def class_names(feature):
    while isinstance(feature, dict):
        if feature.get("_type") == "ClassLabel":
            return feature["names"]
        feature = feature.get("feature")
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=collect.CAT / "derived")
    args = parser.parse_args()
    records = [json.loads(line) for line in (collect.CAT / "graphic-design/layout-templates/crello.jsonl").read_text().splitlines()]
    schema_paths = sorted(collect.WORK.glob("crello-*.parquet"))
    if not schema_paths:
        raise RuntimeError("A source Parquet schema is required to decode the original label indices")
    info = json.loads(pq.ParquetFile(schema_paths[0]).schema_arrow.metadata[b"huggingface"])
    features = info.get("info", info)["features"]
    labels = {key: class_names(feature) for key, feature in features.items() if class_names(feature)}

    def label(key, value):
        names = labels.get(key, [])
        return names[value] if isinstance(value, int) and 0 <= value < len(names) else value

    annotations = collections.defaultdict(list)
    upstream_rows = 0
    cole = [json.loads(line) for line in (collect.CAT / "graphic-design/intent-annotations/opencole.jsonl").read_text().splitlines()]
    for record in cole:
        asset = record["assets"][0]
        if not asset["source_path"].endswith(".parquet"):
            continue
        with archive_reader(asset["archive"]) as archive:
            table = pq.read_table(io.BytesIO(verified_bytes(archive, asset)))
        for row in table.to_pylist():
            upstream_rows += 1
            annotations[str(row["id"])].append({"split_file": asset["source_path"], **row})

    grouped = collections.defaultdict(list)
    for record in records:
        metadata = next(a for a in record["assets"] if a["source_path"].endswith("/record.json"))
        grouped[metadata["archive"]].append((record, metadata))
    output = []
    for archive_name, entries in grouped.items():
        with archive_reader(archive_name) as archive:
            for record, metadata in entries:
                layout = json.loads(verified_bytes(archive, metadata))
                identity = str(layout["id"])
                if identity != record["source_record_id"]:
                    raise ValueError("Layout identity mismatch")
                by_path = {a["source_path"]: a for a in record["assets"]}
                preview_path = layout["preview"]["bytes"]["asset"]
                preview = by_path[preview_path]
                width, height = layout["canvas_width"], layout["canvas_height"]
                length = layout["length"]
                for key in ("type", "left", "top", "width", "height"):
                    if len(layout[key]) != length:
                        raise ValueError("Element length mismatch: " + identity + "/" + key)
                elements = []
                fonts, colors = set(), set()
                for index in range(length):
                    element = {"type": label("type", layout["type"][index])}
                    for key in ("left", "top", "width", "height", "angle", "opacity", "color", "text", "font_size",
                                "font_bold", "font_italic", "text_color", "text_align", "line_height", "letter_spacing"):
                        if isinstance(layout.get(key), list) and index < len(layout[key]):
                            element[key] = layout[key][index]
                    element["normalized_bounds"] = [round(layout[k][index] / divisor, 6)
                        for k, divisor in (("left", width), ("top", height), ("width", width), ("height", height))]
                    if layout.get("font_size", [0] * length)[index] > 0:
                        font = label("font", layout["font"][index])
                        element["font_family"] = font
                        if font:
                            fonts.add(str(font))
                    for key in ("color", "text_color"):
                        value = element.get(key)
                        if isinstance(value, str) and value:
                            colors.add(value)
                    elements.append(element)
                matched = annotations.get(identity, [])
                first = matched[0] if matched else {}
                output.append({"source": "crello", "design_id": identity, "title": layout.get("title"),
                               "format": label("format", layout["format"]), "category": label("category", layout["category"]),
                               "width": width, "height": height, "tags": layout.get("keywords", []),
                               "design_intent": first.get("intention"), "description": first.get("description"),
                               "aesthetic_notes": None, "annotation_variants": matched,
                               "annotation_origin": "OpenCOLE model-generated intent and descriptions; no human aesthetic critique field",
                               "features": {"element_count": length, "font_families": sorted(fonts),
                                            "specified_colors": sorted(colors), "elements": elements},
                               "assets": {"render": locator(preview), "parameters": locator(metadata)},
                               "component_assets": [locator(a) for a in record["assets"] if a["role"] == "image" and a is not preview],
                               "licenses": {"layout": record["license"], "annotations": "Apache-2.0"},
                               "source_urls": [record["source_url"], "https://huggingface.co/datasets/cyberagent/opencole"]})
    if len({r["design_id"] for r in output}) != len(records):
        raise ValueError("Derived designs are not one-to-one with archived layouts")
    output.sort(key=lambda r: r["design_id"])
    args.output.mkdir(parents=True, exist_ok=True)
    temporary = args.output / "crello-designs.jsonl.tmp"
    with temporary.open("w", encoding="utf-8") as out:
        for row in output:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    temporary.replace(args.output / "crello-designs.jsonl")
    summary = {"updated_at": collect.now(), "designs": len(output),
               "with_intent_and_description": sum(bool(r["design_intent"] and r["description"]) for r in output),
               "missing_annotation_design_ids": [r["design_id"] for r in output if not r["annotation_variants"]],
               "upstream_annotation_rows": upstream_rows, "upstream_unique_design_ids": len(annotations),
               "formats": dict(collections.Counter(r["format"] for r in output)),
               "human_visual_review": "not_performed", "model_training": "not_performed"}
    collect.jwrite(args.output / "crello-summary.json", summary)
    collect.jwrite(args.output / "crello-label-maps.json", labels)
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
