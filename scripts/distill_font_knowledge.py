#!/usr/bin/env python3
"""Index declared font facts and exact family-name references, without inventing preferences."""
import argparse
import collections
import hashlib
import importlib.metadata
import json
import re
import shutil
import tempfile
import unicodedata
from pathlib import Path, PurePosixPath

from gfmetadata import FamilyProto, text_format
from catalog_io import read_jsonl
from distill_pamela import digest, encoded, verified_output
from distill_imagereward import require_formal_package

ROOT=Path(__file__).resolve().parents[1]


def family_name(reference):
    match=re.fullmatch(r"(.+)--([0-9]{1,4})",reference)
    raw=match.group(1) if match else reference
    return ' '.join(unicodedata.normalize('NFC',raw).casefold().split()),int(match.group(2)) if match else None


def provided(message,names):
    return {name:getattr(message,name) for name in names if message.HasField(name)}


def parse_profile(data,metadata,assets):
    family=FamilyProto();text_format.Parse(data.decode('utf-8'),family)
    if not family.HasField('name') or not family.name:
        raise ValueError('Source font family has no declared name')
    parent=str(PurePosixPath(metadata['source_path']).parent)
    variants=[]
    for font in family.fonts:
        values=provided(font,('name','style','weight','filename','post_script_name','full_name'))
        filename=values.get('filename')
        if not filename or PurePosixPath(filename).is_absolute() or '..' in PurePosixPath(filename).parts:
            raise ValueError('Source font filename requires review')
        path=parent+'/'+filename;asset=assets.get(path)
        if asset is not None and asset['role']!='native':
            raise ValueError('Declared font file is not a native asset')
        variants.append({**values,'source_path':path,'material':asset,'available_in_verified_corpus':asset is not None})
    licenses=[assets[parent+'/'+name] for name in ('OFL.txt','LICENSE.txt','LICENCE.txt','UFL.txt') if parent+'/'+name in assets]
    profile={'profile_id':'font-family-'+hashlib.sha256(encoded([metadata['source_path'],metadata['sha256']]).encode()).hexdigest()[:24],
        **provided(family,('name','designer','license','date_added')),'category':list(family.category),'subsets':list(family.subsets),
        'axes':[provided(axis,('tag','min_value','max_value')) for axis in family.axes],
        'font_variants':variants,'metadata_asset':metadata,'license_assets':licenses,
        'license_notice_present_in_current_corpus':bool(licenses),
        'source_fields_present':[field.name for field,_ in family.ListFields()],
        'evidence_type':'publisher_metadata_and_formal_asset_associations','glyph_coverage_independently_checked':False}
    return profile


def link_fonts(profiles,design_sets):
    names=collections.defaultdict(list)
    for profile in profiles:names[family_name(profile['name'])[0]].append(profile['profile_id'])
    output=[]
    for source,designs in sorted(design_sets.items()):
        for design in designs:
            for index,reference in enumerate(design['features']['font_families']):
                key,weight=family_name(reference);matches=sorted(names.get(key,[]))
                output.append({'source':source,'design_id':design['design_id'],'source_font_reference':reference,
                    'source_field':'/features/font_families/'+str(index),'normalized_family_key':key,
                    'weight_from_source_name_suffix':weight,'matching_family_profile_ids':matches,
                    'match_state':'unique_exact_family_name' if len(matches)==1 else 'ambiguous_exact_family_name' if matches else 'unmatched'})
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--metadata-cache',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=ROOT/'catalog/distilled/font-knowledge')
    args=parser.parse_args()
    paths={'catalog':ROOT/'catalog/typography/font-families/google-fonts.jsonl',
        'pin':ROOT/'intake/pins/google-fonts.json','version':ROOT/'intake/discovery/20261026-google-fonts-metadata-version.json',
        'lica':ROOT/'catalog/derived/lica-designs.jsonl','crello':ROOT/'catalog/derived/crello-designs.jsonl'}
    version=json.loads(paths['version'].read_text());pin=json.loads(paths['pin'].read_text())
    if version['revision']!=pin['revision']:
        raise ValueError('Font metadata version differs from the source collection pin')
    parser_version=importlib.metadata.version('gfmetadata')
    if parser_version!=version['parser']['version']:
        raise ValueError('Metadata parser version differs from its verified version')
    assets={}
    packages={}
    for record in read_jsonl(paths['catalog']):
        for asset in record['assets']:
            if asset['source_path'] in assets and assets[asset['source_path']]!=asset:
                raise ValueError('Conflicting source font asset')
            assets[asset['source_path']]=asset
            if asset['archive'] not in packages:packages[asset['archive']]=json.loads((ROOT/'catalog/packages'/(asset['archive']+'.json')).read_text())
            require_formal_package(asset,packages[asset['archive']])
    specs=version['metadata_files']
    if {s['path'] for s in specs}!={p for p in assets if p.endswith('/METADATA.pb')}:
        raise ValueError('Metadata source version does not cover the selected formal catalog')
    for spec in specs:
        path=args.metadata_cache/(spec['sha256']+'.pb');asset=assets[spec['path']];data=path.read_bytes()
        if (len(data)!=spec['bytes'] or hashlib.sha256(data).hexdigest()!=spec['sha256'] or spec['sha256']!=asset['sha256']
                or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=spec['git_blob']):
            raise ValueError('Metadata cache differs from the pinned source or archived content')
    inputs={k:digest(p) for k,p in paths.items()}
    inputs.update({'builder':digest(Path(__file__)),'helper':digest(Path(__file__).with_name('distill_pamela.py')),
        'material_gate':digest(Path(__file__).with_name('distill_imagereward.py')),
        'gfmetadata_version':parser_version,'protobuf_version':importlib.metadata.version('protobuf')})
    fingerprint=hashlib.sha256(encoded(inputs).encode()).hexdigest()
    if args.output.exists():
        saved=json.loads((args.output/'manifest.json').read_text())
        if saved['input_fingerprint']!=fingerprint:raise ValueError('Inputs changed; use a new output directory')
        for entry in saved['outputs']:verified_output(args.output,entry)
        print(encoded({'state':'unchanged','summary':saved['summary']}));return
    profiles=[parse_profile((args.metadata_cache/(s['sha256']+'.pb')).read_bytes(),assets[s['path']],assets) for s in specs]
    links=link_fonts(profiles,{name:list(read_jsonl(paths[name])) for name in ('lica','crello')})
    listed={f['source_path'] for p in profiles for f in p['font_variants']}
    unlisted=[{'source_path':path,'material':asset,'state':'not_listed_in_selected_family_metadata'} for path,asset in sorted(assets.items()) if asset['role']=='native' and path not in listed]
    summary={'font_family_profiles':len(profiles),'declared_font_variants':sum(len(p['font_variants']) for p in profiles),
        'declared_variants_archived':sum(f['available_in_verified_corpus'] for p in profiles for f in p['font_variants']),
        'variable_family_profiles':sum(bool(p['axes']) for p in profiles),'unlisted_native_font_records_preserved':len(unlisted),
        'family_license_notice_missing_from_current_catalog':sum(not p['license_notice_present_in_current_corpus'] for p in profiles),
        'declared_license_codes':dict(collections.Counter(p.get('license') for p in profiles)),
        'design_font_references':len(links),'unique_exact_family_links':sum(r['match_state']=='unique_exact_family_name' for r in links),
        'unmatched_font_references_preserved':sum(r['match_state']=='unmatched' for r in links),
        'ambiguous_font_references_preserved':sum(r['match_state']=='ambiguous_exact_family_name' for r in links),
        'matched_designs_by_source':{s:len({r['design_id'] for r in links if r['source']==s and r['match_state']=='unique_exact_family_name'}) for s in ('lica','crello')},
        'new_font_binaries_downloaded':0,'training_preference_labels_created':0}
    families={'font-families':profiles,'design-font-references':links,'unlisted-native-fonts':unlisted}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    estimated=sum(len((encoded(r)+'\n').encode()) for rows in families.values() for r in rows)
    if shutil.disk_usage(args.output.parent).free<6*1024**3+estimated+65536:raise RuntimeError('Cloud free-disk reserve reached')
    with tempfile.TemporaryDirectory(prefix='.font-knowledge-',dir=args.output.parent) as directory:
        stage=Path(directory)/'verified';stage.mkdir();outputs=[]
        for name,rows in families.items():
            path=stage/(name+'.jsonl');path.write_text(''.join(encoded(r)+'\n' for r in rows),encoding='utf-8')
            outputs.append({'path':path.name,'rows':len(rows),'bytes':path.stat().st_size,'sha256':digest(path)})
        manifest={'state':'source_font_knowledge_prepared','input_fingerprint':fingerprint,'inputs':inputs,'source_repo':'google/fonts',
            'source_revision':version['revision'],'summary':summary,'outputs':outputs,'raw_material_counters_advanced':False,
            'model_training':'not_performed','font_rendering':'not_performed',
            'limitations':['Profiles retain selected publisher-declared metadata facts; native glyph coverage and visual quality were not tested.',
                'Each family keeps its own license declaration and archived notices. A missing notice in this partial catalog does not prove that upstream lacks a license.',
                'Exact matching normalizes Unicode/case/whitespace and only separates a trailing numeric --weight reference; punctuation and unrelated family names are not fuzzy-matched.',
                'A family match is not a resolved font variant or a font-pairing recommendation. Unmatched/ambiguous names remain explicit.',
                'Variable-axis ranges are source metadata; a default variant weight does not limit a variable font to that weight.',
                'Profiles and layout associations are factual retrieval knowledge, not human preference labels or newly collected font binaries.']}
        (stage/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');stage.rename(args.output)
    print(encoded({'state':'source_font_knowledge_prepared','summary':summary}))


if __name__=='__main__':main()
