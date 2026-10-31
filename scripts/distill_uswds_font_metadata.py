#!/usr/bin/env python3
"""Offline source font roles and exact typed references, with no font binaries or rendering."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import shutil
from pathlib import Path

from collect_uswds_type_spacing import ROOT
from collect_rico_train_metadata import checked
from distill_uswds_type_spacing import build as verify_parent,span
from distill_rico_annotation_metadata import digest,encode,sha
from literal_font_yaml import font_rows

PLAN=ROOT/'intake/discovery/20261031-uswds-font-metadata-plan.json'
FILES={
    '_data/tokens/typesetting/family.yml':('69b3f9039c46deb6aac1991bce8c2b958906f82c',1430),
    '_data/tokens/typesetting/meta.yml':('b04b4adf95be0ca06d4bb5e846a2c0b1909baf35',14),
    '_data/tokens/typesetting/stack.yml':('da211f03574dd37ef227d14fc8365c8c99efa0b8',449),
    '_data/tokens/typesetting/weight.yml':('6e9584457d5a4556a50afb9de6238d31968197b1',534)}
SCRIPTS=['distill_uswds_font_metadata.py','literal_font_yaml.py','literal_token_yaml.py','distill_uswds_type_spacing.py',
    'collect_uswds_type_spacing.py','collect_rico_train_metadata.py','distill_rico_annotation_metadata.py']


def frozen(path):
    m=json.loads(path.read_text());groups={}
    for e in m['outputs']:
        if Path(e['path']).name!=e['path']:raise ValueError('Unreviewed frozen output path')
        raw=(path.parent/e['path']).read_bytes()
        if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Frozen output differs')
        if e['path'].endswith('.jsonl'):groups[e['path']]=[json.loads(l) for l in raw.splitlines()]
    return m,groups


def inputs():
    p=json.loads(PLAN.read_text())
    if (p['repo'],p['revision'],p['data_license'],p['maximum_new_download_bytes'])!=('uswds/uswds-site','af13d80f071c3d897bee422f51954d9d7d156474','CC0-1.0',0):raise ValueError('Original font data identity/grant/offline scope differs')
    if {k:(e['git_blob_sha'],e['bytes']) for k,e in p['files'].items()}!=FILES:raise ValueError('Source file allowlist differs')
    if p['parent_manifest']!='catalog/distilled/uswds/type-spacing-001/manifest.json':raise ValueError('Unreviewed original context parent')
    parent=ROOT/p['parent_manifest']
    if not parent.exists():raise FileNotFoundError('Verified original context parent missing')
    with contextlib.redirect_stdout(io.StringIO()):verify_parent(parent.parent)
    pm,pg=frozen(parent);source={}
    for path,(blob,size) in FILES.items():
        b=(ROOT/p['cache']/blob).read_bytes();checked(b,blob,size)
        if sha(b)!=p['files'][path]['sha256']:raise ValueError('Original source SHA differs')
        source[path]=b.decode()
    manifests=[ROOT/'catalog/distilled/font-knowledge/manifest.json']+[
        ROOT/f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1,78)]
    prior_hashes={};names=collections.defaultdict(list)
    for path in manifests:
        _,groups=frozen(path);prior_hashes[str(path.relative_to(ROOT))]=sha(path.read_bytes())
        name='font-families.jsonl' if path.parent.name=='font-knowledge' else 'family-profiles.jsonl'
        for r in groups[name]:names[r['name']].append({'profile_id':r['profile_id'],'path':str((path.parent/name).relative_to(ROOT)),
            'record_sha256':digest(r),'exact_name_original':r['name'],'source_manifest':str(path.relative_to(ROOT)),
            'source_license_label':r['license'],'font_bytes_or_version_equivalence_verified':False})
    return p,parent,pm,pg,source,prior_hashes,names


def build(output):
    p,parent,pm,pg,source,prior_hashes,names=inputs()
    fp={'plan_sha256':sha(PLAN.read_bytes()),'parent_manifest_sha256':sha(parent.read_bytes()),
        'prior_font_manifests':prior_hashes,'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old,_=frozen(output/'manifest.json')
        if old['input_fingerprint']!=fp:raise ValueError('Changed inputs need a new output version')
        if {x.name for x in output.iterdir()}!={'manifest.json'}|{e['path'] for e in old['outputs']}:raise ValueError('Existing output file set differs')
        print(json.dumps({'state':'unchanged_after_source_parent_prior_script_and_output_sha_verification','counts':old['counts']}));return
    context=[o['occurrence_id'] for o in pg['guidance-occurrences.jsonl'] if o['source_path'].endswith('/overview.md')]
    rows=[];fields=0
    for path,text in source.items():
        base=path.endswith('/meta.yml')
        for r in font_rows(text,base):
            d=r['source_record_original'];keys=set(d);group=r['group_path']
            if path.endswith('/family.yml'):
                valid=(group==['font'] and keys in ({'token','name','stack','normal'},{'token','name','stack-name','stack','normal'})) or (group in (['type'],['role']) and keys=={'token','default'})
            elif path.endswith('/stack.yml'):valid=not group and keys=={'token','value'}
            elif path.endswith('/weight.yml'):valid=(group==['system'] and keys=={'token','value'}) or (group==['theme'] and keys=={'token','default'})
            else:valid=not group and keys=={'normal'}
            if not valid:raise ValueError('Unreviewed font metadata source schema')
            sid='uswds-font-metadata-'+digest([p['repo'],p['revision'],path,group,r['source_row_index'],d])[:24]
            fs=[{k:v for k,v in f.items() if k not in ('start','end')}|{'source_span':span(text,f['start'],f['end'])} for f in r['source_fields']];fields+=len(fs)
            rows.append({'sample_id':sid,'source_path':path,'source_group_path':group,'source_row_index':r['source_row_index'],
                'source_record_original':d,'source_record_sha256':digest(d),'source_field_order':list(d),'source_fields':fs,
                'source_row_span':span(text,r['start'],r['end']),'source_context_occurrence_ids':context,
                'source_configuration_only':True,'independently_measured_font_metrics':False,'native_font_bytes_or_version_verified':False,
                'universal_aesthetic_rule':False,'human_preference_vote':False})
    def select(suffix,group):return [r for r in rows if r['source_path'].endswith('/'+suffix+'.yml') and r['source_group_path']==group]
    def index(values):
        result={}
        for r in values:
            k=encode(r['source_record_original']['token'])
            if k in result:raise ValueError('Repeated typed source token')
            result[k]=r
        return result
    fonts=index(select('family',['font']));types=index(select('family',['type']));stacks=index(select('stack',[]));weights=index(select('weight',['system']))
    normal=select('meta',[])
    if len(normal)!=1:raise ValueError('Expected one base normal source value')
    links=[]
    def link(row,field,targets,kind,allow_false=False):
        value=row['source_record_original'][field];disabled=type(value)is bool and value is False
        if disabled and not allow_false:raise ValueError('Unexpected false target')
        target=None if disabled else targets.get(encode(value))
        if not disabled and target is None:raise ValueError('Unresolved exact typed source reference')
        links.append({'source_sample_id':row['sample_id'],'source_field':field,'source_value_original':value,
            'target_sample_id':None if disabled else target['sample_id'],'relation_kind':kind,
            'relation_state':'explicit_boolean_false_no_target' if disabled else 'exact_typed_source_token_reference',
            'value_rewritten':False,'native_font_or_rendered_output_equivalence_inferred':False})
    for r in fonts.values():
        link(r,'stack',stacks,'font_fallback_stack_reference')
        links.append({'source_sample_id':r['sample_id'],'source_field':'normal','source_value_original':r['source_record_original']['normal'],
            'target_sample_id':normal[0]['sample_id'],'target_field':'normal','target_value_original':normal[0]['source_record_original']['normal'],
            'relation_kind':'original_font_and_base_normal_parameters','relation_state':'source_configuration_parameters_only',
            'formula_evaluated':False,'independent_font_measurement':False})
    for r in types.values():link(r,'default',fonts,'type_default_font_reference',True)
    for r in select('family',['role']):link(r,'default',types,'role_default_type_reference')
    for r in select('weight',['theme']):link(r,'default',weights,'theme_default_weight_reference',True)
    prior_links=[]
    for r in fonts.values():
        name=r['source_record_original']['name']
        for ref in names.get(name,[]):prior_links.append({'source_sample_id':r['sample_id'],'exact_source_name_original':name,
            'prior_profile_ref':ref,'equality_scope':'Exact original family-name string only; font bytes, version, metrics, licence scope and rendering equivalence are not established.'})
    counts={'source_metadata_rows':len(rows),'source_scalar_fields':fields,'source_font_entries':len(fonts),
        'source_type_defaults':len(types),'source_role_defaults':len(select('family',['role'])),'source_fallback_stacks':len(stacks),
        'source_weight_system_rows':len(weights),'source_weight_theme_rows':len(select('weight',['theme'])),
        'source_base_normal_rows':len(normal),'typed_source_relationships':len(links),
        'explicit_false_default_relationships':sum(r['relation_state']=='explicit_boolean_false_no_target' for r in links),
        'exact_prior_family_name_links':len(prior_links),'source_font_entries_matching_prior_names':len({r['source_sample_id'] for r in prior_links})}
    m={'state':'original_font_roles_fallbacks_weights_and_normal_parameters_prepared_offline','source_repo':p['repo'],'source_revision':p['revision'],
        'plan':str(PLAN.relative_to(ROOT)),'parent_manifest':p['parent_manifest'],'input_fingerprint':fp,'sources':p['files'],
        'license':'CC0-1.0','attribution':pm['attribution'],'counts':counts,'new_download_bytes':0,'new_source_candidates':0,
        'new_independent_designs':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,
        'formal_font_profiles_promoted':0,'model_training':'not_performed',
        'limitations':['Original source configuration and exact name/default references only; no font binaries, versions, browser rendering or measured optical size.',
            'Seven source false defaults remain boolean false with no invented target. Absent stack-name fields remain absent.',
            'Source normal/base normal values remain original parameters. No template, Sass, YAML constructor or normalization formula is executed.',
            'Fallback strings stay complete and in original order; actual system availability and font licence rights are not inferred.',
            'Prior exact family-name matches reference their separate publisher metadata/licence notices, preserving all old formal/source-only availability boundaries.',
            'The original documentation-project CC0 grant does not license font/logo assets or imply government endorsement; no universal aesthetic rules or human votes.']}
    files={name+'.jsonl':''.join(encode(r)+'\n' for r in values).encode() for name,values in [
        ('source-metadata',rows),('typed-source-links',links),('prior-family-name-links',prior_links)]}
    for name in ['SOURCE_LICENSE.md','ATTRIBUTION.txt']:files[name]=(parent.parent/name).read_bytes()
    if any(len(b)>2*1024**2 for b in files.values()):raise ValueError('Metadata exceeds partition bound')
    m['outputs']=[{'path':n,'bytes':len(b),'sha256':sha(b)} for n,b in files.items()];files['manifest.json']=(json.dumps(m,indent=2)+'\n').encode()
    if shutil.disk_usage(ROOT).free<6*1024**3+sum(map(len,files.values())):raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for n,b in files.items():(output/n).write_bytes(b)
    print(json.dumps({'state':m['state'],'counts':counts}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.output)
