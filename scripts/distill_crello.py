#!/usr/bin/env python3
"""Prepare source-grounded layout targets while preserving both source split namespaces."""
import argparse
import collections
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

from catalog_io import read_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package

ROOT = Path(__file__).resolve().parents[1]


def source_split(path):
    match = re.fullmatch(r"data/(train|validation|test)-[^/]+\.parquet", path)
    if not match:
        raise ValueError("Unrecognized official source split file")
    return match.group(1)


def build_samples(designs, source_records, annotation_assets):
    records = {r["source_record_id"]: r for r in source_records}
    if len(records) != len(source_records) or len({r['design_id'] for r in designs}) != len(designs):
        raise ValueError("Duplicate design source identifiers")
    if {r["design_id"] for r in designs} != set(records):
        raise ValueError("Derived and archived design identifiers differ")
    output = []
    for design in sorted(designs, key=lambda r:r["design_id"]):
        did = design["design_id"]
        record = records[did]
        native = {a["source_path"]:a for a in record["assets"]}
        for asset in [*design["assets"].values(), *design["component_assets"]]:
            original = native.get(asset["source_path"])
            if not original or any(original.get(k) != v for k,v in asset.items()):
                raise ValueError("Design material pointer differs from its archived record")
        variants = design["annotation_variants"]
        if len(variants) != 1:
            raise ValueError("Annotation variants require explicit source review")
        variant = variants[0]
        if variant["id"] != did or variant["intention"] != design["design_intent"] or variant["description"] != design["description"]:
            raise ValueError("Synthetic annotation differs from its design association")
        annotation = annotation_assets[variant["split_file"]]
        layout_split = source_split(record["metadata"]["parquet"])
        annotation_split = source_split(variant["split_file"])
        held_out = layout_split != "train" or annotation_split != "train"
        features = design["features"]
        if len(features["elements"]) != features["element_count"]:
            raise ValueError("Source element count mismatch")
        sample_id = "crello-layout-" + hashlib.sha256(encoded([did, design["assets"]["parameters"]["sha256"], annotation["sha256"]]).encode()).hexdigest()[:24]
        output.append({"sample_id":sample_id, "design_id":did, "task":"reconstruct_source_layout_from_synthetic_intent",
            "inputs":{"design_intent":design["design_intent"], "canvas":{"width":design["width"],"height":design["height"]},
                      "component_assets":design["component_assets"]},
            "target_layout":features, "source_description":design["description"], "source_aesthetic_notes":design["aesthetic_notes"],
            "source_materials":design["assets"], "source_splits":{"crello":layout_split,"opencole":annotation_split},
            "usage":"held_out_evaluation" if held_out else "training",
            "eligible_for_training":not held_out and bool(design["design_intent"]),
            "source_rows":{"crello":{"parquet":record["metadata"]["parquet"],"row":record["metadata"]["row"]},
                           "opencole":{"parquet":variant["split_file"],"design_id":did,"annotation_asset":annotation}},
            "annotation_origin":design["annotation_origin"], "licenses":design["licenses"], "source_urls":design["source_urls"],
            "category":design["category"], "format":design["format"]})
    summary = {"design_samples":len(output), "layout_elements":sum(r["target_layout"]["element_count"] for r in output),
        "component_asset_references":sum(len(r["inputs"]["component_assets"]) for r in output),
        "layout_source_splits":dict(collections.Counter(r["source_splits"]["crello"] for r in output)),
        "annotation_source_splits":dict(collections.Counter(r["source_splits"]["opencole"] for r in output)),
        "layout_test_with_train_annotation":sum(r["source_splits"]=={"crello":"test","opencole":"train"} for r in output),
        "held_out_samples":sum(r["usage"]=="held_out_evaluation" for r in output),
        "training_eligible_samples":sum(r["eligible_for_training"] for r in output),
        "missing_source_descriptions_preserved":sum(not r["source_description"] for r in output),
        "null_aesthetic_notes_preserved":sum(r["source_aesthetic_notes"] is None for r in output),
        "original_source_splits_preserved":True}
    return output, summary


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"catalog/distilled/crello")
    args=parser.parse_args()
    paths={"derived":ROOT/"catalog/derived/crello-designs.jsonl",
           "catalog":ROOT/"catalog/graphic-design/layout-templates/crello.jsonl",
           "annotation_catalog":ROOT/"catalog/graphic-design/intent-annotations/opencole.jsonl",
           "annotation_version":ROOT/"intake/discovery/20261026-opencole-archived-version.json",
           "layout_license":ROOT/"catalog/distilled/rapidata/batch-001/CDLA-Permissive-2.0.txt",
           "annotation_license":ROOT/"intake/licenses/Apache-2.0.txt"}
    inputs={k:digest(p) for k,p in paths.items()}
    inputs.update({"builder":digest(Path(__file__)),"helper":digest(Path(__file__).with_name('distill_pamela.py')),
                   "material_gate":digest(Path(__file__).with_name('distill_imagereward.py'))})
    fingerprint=hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        previous=json.loads((args.output/'manifest.json').read_text())
        if previous['input_fingerprint']!=fingerprint:
            raise ValueError('Inputs changed; use a new output directory')
        for entry in previous['outputs']:verified_output(args.output,entry)
        print(encoded({'state':'unchanged','summary':previous['summary']}));return
    source_records=list(read_jsonl(paths['catalog']))
    annotation_records=list(read_jsonl(paths['annotation_catalog']))
    annotations={a['source_path']:a for r in annotation_records for a in r['assets'] if a['source_path'].endswith('.parquet')}
    version=json.loads(paths['annotation_version'].read_text())
    for row in version['annotation_files']:
        if annotations[row['source_path']]['sha256']!=row['sha256']:
            raise ValueError('Fixed annotation version differs from its archived content')
    checked_packages={}
    for record in source_records+annotation_records:
        for asset in record['assets']:
            name=asset['archive']
            if name not in checked_packages:
                checked_packages[name]=json.loads((ROOT/'catalog/packages'/(name+'.json')).read_text())
            require_formal_package(asset,checked_packages[name])
    rows,summary=build_samples(list(read_jsonl(paths['derived'])),source_records,annotations)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(args.output.parent).free<6*1024**3+sum(len((encoded(r)+'\n').encode()) for r in rows)+65536:
        raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.crello-',dir=args.output.parent) as directory:
        stage=Path(directory)/'verified';stage.mkdir()
        data=stage/'layout-samples.jsonl'
        data.write_text(''.join(encoded(r)+'\n' for r in rows),encoding='utf-8')
        outputs=[{'path':data.name,'rows':len(rows),'bytes':data.stat().st_size,'sha256':digest(data)}]
        for key,name in (('layout_license','LAYOUT_LICENSE.txt'),('annotation_license','ANNOTATION_LICENSE.txt')):
            target=stage/name
            target.write_bytes(paths[key].read_bytes())
            outputs.append({'path':name,'rows':None,'bytes':target.stat().st_size,'sha256':digest(target)})
        manifest={'state':'source_layout_samples_prepared','input_fingerprint':fingerprint,'inputs':inputs,'summary':summary,
            'sources':{'crello':{'repo':'cyberagent/crello','revision':'7997e2f434ee4aa73cf4cdf22c5954cb175872e1','data_license':'CDLA-Permissive-2.0'},
                       'opencole':{'repo':version['repo'],'revision':version['revision'],'annotation_license':'Apache-2.0'}},
            'outputs':outputs,
            'raw_material_counters_advanced':False,'model_training':'not_performed','human_visual_review':'not_performed',
            'limitations':['Targets copy previously extracted source layout properties and archived material pointers; original Parquet/layout bytes and image pixels were not independently reread in this iteration.',
                'Intent and description are OpenCOLE model-generated labels, not human aesthetic judgments.',
                'Both source split namespaces remain explicit. A held-out split in either source prevents training eligibility.',
                'Original coordinates, including out-of-canvas values, nulls and empty descriptions, are retained without clipping or filling.',
                'Source fonts, media and annotation rights remain distinct; no independent new designs or raw files are added.']}
        (stage/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        stage.rename(args.output)
    print(encoded({'state':'source_layout_samples_prepared','summary':summary}))


if __name__=='__main__':main()
