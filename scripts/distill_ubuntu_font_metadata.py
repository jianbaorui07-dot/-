#!/usr/bin/env python3
"""Index Ubuntu-specific source-only family facts and exact references without promoting native assets."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
from distill_font_knowledge import parse_profile, family_name

ROOT=Path(__file__).resolve().parents[1]


def sha(value):return hashlib.sha256(value).hexdigest()
def encode(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))


def link(profiles,references,excluded=None):
    excluded=excluded or set()
    names={}
    for p in profiles:
        key=family_name(p['name'])[0]
        if key in names:raise ValueError('Ambiguous source-only family identity')
        names[key]=p
    records=[]
    for position,reference in enumerate(references):
        if reference['match_state']!='unmatched':continue
        identity=(reference['source'],reference['design_id'],reference['source_field'],reference['source_font_reference'])
        if identity in excluded:continue
        key,weight=family_name(reference['source_font_reference'])
        if key!=reference['normalized_family_key'] or weight!=reference['weight_from_source_name_suffix']:raise ValueError('Original reference normalization differs')
        if key not in names:continue
        records.append({'source_reference_row':position,'design_id':reference['design_id'],'design_source':reference['source'],
            'source_field':reference['source_field'],'source_font_reference':reference['source_font_reference'],
            'source_weight_suffix':weight,'normalized_family_key':key,'source_family_profile_id':names[key]['profile_id'],
            'source_family_name':names[key]['name'],'association_type':'exact_family_name_to_pinned_source_metadata',
            'native_variant_resolved':False,'native_font_availability_rechecked':False,'human_font_preference_label':False})
    return records


def validate_ubuntu_notice(source_path, compressed):
    if source_path != 'ufl/ubuntu/METADATA.pb':
        raise ValueError('Only the reviewed Ubuntu family is allowed')
    for phrase in ['ubuntu font licence version 1.0', 'each copy of the font software',
                   'must be distributed entirely under this licence', 'copyright holder']:
        if phrase not in compressed:
            raise ValueError('Ubuntu-specific notice requires review')


def build(cache,output):
    sources=json.loads((cache/'sources.json').read_text());profiles=[];inputs={}
    prior_manifests={};prior_profile_ids=set();excluded=set();prior_reference_hashes=set()
    for path in sorted((ROOT/'catalog/distilled/font-knowledge').glob('source-only-batch-*/manifest.json')):
        if path.parent.name>=output.name:continue
        old_source=json.loads(path.read_text());prior_manifests[str(path.relative_to(ROOT))]=sha(path.read_bytes())
        prior_reference_hashes.add(old_source['prior_reference_sha256'])
        for entry in old_source['outputs']:
            if Path(entry['path']).name!=entry['path']:raise ValueError('Prior source output path leaves batch')
            data=(path.parent/entry['path']).read_bytes()
            if len(data)!=entry['bytes'] or sha(data)!=entry['sha256']:raise ValueError('Prior source-only output checksum mismatch')
            for line in data.splitlines():
                row=json.loads(line)
                if entry['path']=='family-profiles.jsonl':prior_profile_ids.add(row['profile_id'])
                elif entry['path']=='design-source-links.jsonl':excluded.add((row['design_source'],row['design_id'],row['source_field'],row['source_font_reference']))
    if not sources or any(s['repo']!='google/fonts' or s['revision']!='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0' for s in sources):raise ValueError('Source-only batch pin differs')
    for source in sources:
        data=(cache/source['git_blob_sha']).read_bytes()
        if len(data)!=source['bytes'] or sha(data)!=source['sha256'] or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=source['git_blob_sha']:raise ValueError('Pinned source text blob mismatch')
        inputs[source['path']]=source['sha256']
    for source in sources:
        if not source['path'].endswith('/METADATA.pb'):continue
        parent=str(Path(source['path']).parent);notice=next(s for s in sources if s['path']==parent+'/UFL.txt')
        text=(cache/notice['git_blob_sha']).read_text();compressed=' '.join(text.split()).lower()
        validate_ubuntu_notice(source['path'], compressed)
        p=parse_profile((cache/source['git_blob_sha']).read_bytes(),{'source_path':source['path'],'sha256':source['sha256']},{})
        if p['license']!='UFL':raise ValueError('Family metadata/notice license mismatch')
        for key in ['metadata_asset','license_assets','license_notice_present_in_current_corpus']:p.pop(key)
        for variant in p['font_variants']:
            variant.pop('material');variant.pop('available_in_verified_corpus')
        p['profile_id']='source-'+p['profile_id'];p['metadata_reference']=source;p['family_notice_reference']=notice
        p['evidence_type']='publisher_metadata_only_no_formal_asset_promotion';p['native_font_availability_rechecked']=False;p['native_variant_or_visual_verification_performed']=False
        if p['profile_id'] not in prior_profile_ids:profiles.append(p)
    old_manifest_path=ROOT/'catalog/distilled/font-knowledge/manifest.json';old=json.loads(old_manifest_path.read_text());references_path=old_manifest_path.parent/'design-font-references.jsonl';raw=references_path.read_bytes();expected=next(e for e in old['outputs'] if e['path']==references_path.name)
    if sha(raw)!=expected['sha256']:raise ValueError('Existing reference artifact changed')
    if prior_reference_hashes and prior_reference_hashes!={sha(raw)}:raise ValueError('Prior source-only links used different original references')
    references=[json.loads(l) for l in raw.splitlines()];links=link(profiles,references,excluded)
    for row in links:
        original=references[row['source_reference_row']];profile=next(p for p in profiles if p['profile_id']==row['source_family_profile_id'])
        if row['design_id']!=original['design_id'] or row['source_font_reference']!=original['source_font_reference'] or row['source_family_name']!=profile['name']:raise ValueError('Source design association changed')
        if family_name(original['source_font_reference'])!=(family_name(profile['name'])[0],row['source_weight_suffix']):raise ValueError('Nonexact family match')
    files={'family-profiles.jsonl':''.join(encode(p)+'\n' for p in profiles).encode(),'design-source-links.jsonl':''.join(encode(r)+'\n' for r in links).encode()}
    manifest={'state':'source_only_font_knowledge_and_exact_design_links_prepared','source_repo':'google/fonts','source_revision':sources[0]['revision'],
        'builder_sha256':sha(Path(__file__).read_bytes()),'parser_helper_sha256':sha((ROOT/'scripts/distill_font_knowledge.py').read_bytes()),
        'gfmetadata_version':importlib.metadata.version('gfmetadata'),'protobuf_version':importlib.metadata.version('protobuf'),
        'inputs':inputs,'prior_source_only_manifest_sha256':prior_manifests,'prior_reference_manifest_sha256':sha(old_manifest_path.read_bytes()),'prior_reference_sha256':sha(raw),
        'source_family_profiles':len(profiles),'declared_variants':sum(len(p['font_variants']) for p in profiles),'new_source_only_design_family_links':len(links),
        'formal_font_profiles_promoted':0,'native_fonts_downloaded':0,'raw_material_counters_advanced':False,'human_preference_labels_created':0,
        'outputs':[{'path':name,'bytes':len(data),'sha256':sha(data)} for name,data in files.items()],
        'limitations':['Family and weight-suffix references do not resolve native variants, inspect glyph coverage or establish font pairing quality.','Existing formal profiles and original match states remain unchanged.','Publisher metadata and adjacent family notice evidence are not independent visual or legal review.']}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
    if output.exists():
        if {p.name for p in output.iterdir()}!=set(files) or any((output/name).read_bytes()!=data for name,data in files.items()):raise ValueError('Changed source-only artifacts require a new output')
        print(json.dumps({'state':'unchanged','profiles':len(profiles),'links':len(links)}));return
    output.mkdir(parents=True)
    for name,data in files.items():(output/name).write_bytes(data)
    print(json.dumps({'state':manifest['state'],'profiles':len(profiles),'links':len(links)}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--cache',type=Path,default=ROOT/'.collection-work/source-checks/font-metadata-001');parser.add_argument('--output',type=Path,default=ROOT/'catalog/distilled/font-knowledge/source-only-batch-001');args=parser.parse_args();build(args.cache,args.output)
