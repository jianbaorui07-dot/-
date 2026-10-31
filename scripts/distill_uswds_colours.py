#!/usr/bin/env python3
"""Preserve scoped original colour definitions, role candidates and attributed source claims."""
import argparse
import collections
import contextlib
import fcntl
import io
import json
import re
import shutil
from pathlib import Path

from collect_uswds_type_spacing import ROOT
from collect_rico_train_metadata import checked
from distill_uswds_font_metadata import frozen,build as verify_parent
from distill_uswds_type_spacing import span
from distill_govuk_colours import prior_colors,rgb8
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest,encode,sha
from literal_colour_yaml import colour_rows

PLAN=ROOT/'intake/discovery/20261031-uswds-colour-metadata-plan.json'
SPANS=ROOT/'intake/discovery/20261031-uswds-colour-guidance-spans.json'
PRIORS=['radix-colors','auric-contrast/knowledge-001','colour-dictionary/metadata-001','colour-website/metadata-001','govuk-guidance/colours-001']
SCRIPTS=['distill_uswds_colours.py','literal_colour_yaml.py','literal_token_yaml.py','distill_uswds_font_metadata.py',
    'distill_uswds_type_spacing.py','distill_govuk_colours.py','distill_govuk_guidance.py','distill_rico_annotation_metadata.py','prepare_distillation.py']
FILES={'_data/tokens/color.yml':('a42d20c445cd9557ca0257a93b7940e8ad1bc12f',27431),
    'pages/design-tokens/color/overview.md':('493ba0576abf3e2f0d73e0b6bacf2c3f44619b96',15545),
    'pages/design-tokens/color/system-tokens.md':('a4880bc6b9c419de036cb94a9b2453e94fb47119',9975),
    'pages/design-tokens/color/state-tokens.md':('4de1333f0b64d5f25cf1433d978f26edf4c6b06b',9924)}


def value_projection(original):
    if 'value' not in original:return 'default_token_reference_only',None
    value=original['value']
    if type(value)is bool and value is False:return 'source_boolean_false',None
    if isinstance(value,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',value):return 'opaque_hex_literal',rgb8(value)
    if value=='transparent' and isinstance(value,str):return 'special_source_literal',None
    raise ValueError('Unreviewed colour value; no implicit RGB or boolean coercion')


def inputs():
    p=json.loads(PLAN.read_text());selection=json.loads(SPANS.read_text())
    if (p['repo'],p['revision'],p['data_license'],p['maximum_new_download_bytes'])!=('uswds/uswds-site','af13d80f071c3d897bee422f51954d9d7d156474','CC0-1.0',0):raise ValueError('Unreviewed original source identity or offline grant')
    if {k:(e['git_blob_sha'],e['bytes']) for k,e in p['files'].items()}!=FILES:raise ValueError('Fixed text allowlist differs')
    if (selection['repo'],selection['revision'],selection['data_license'])!=(p['repo'],p['revision'],p['data_license']):raise ValueError('Selected condition source identity differs')
    if p['parent_manifest']!='catalog/distilled/uswds/font-metadata-001/manifest.json':raise ValueError('Unreviewed parent context')
    parent=ROOT/p['parent_manifest']
    if not parent.exists():raise FileNotFoundError('Verified source parent is missing')
    with contextlib.redirect_stdout(io.StringIO()):verify_parent(parent.parent)
    pm,_=frozen(parent);source={}
    for path,(blob,size) in FILES.items():
        raw=(ROOT/p['cache']/blob).read_bytes();checked(raw,blob,size)
        if sha(raw)!=p['files'][path]['sha256']:raise ValueError('Source SHA differs')
        source[path]=raw.decode()
    prior_hashes={};refs=collections.defaultdict(list)
    for name in PRIORS:
        folder=ROOT/'catalog/distilled'/name;mf=folder/'manifest.json';m,g=frozen(mf);prior_hashes[str(mf.relative_to(ROOT))]=sha(mf.read_bytes())
        items=prior_colors(name,g) if name!='govuk-guidance/colours-001' else (
            ('source-colours.jsonl',r,r['occurrence_id'],'/source_record_original/colour',r['source_record_original']['colour']) for r in g['source-colours.jsonl'])
        for file,row,rid,ptr,value in items:
            refs[tuple(rgb8(value))].append({'path':str((folder/file).relative_to(ROOT)),'record_id':rid,'record_sha256':digest(row),
                'value_json_pointer':ptr,'hex_original':value,'source_manifest':str(mf.relative_to(ROOT)),'source_license':m['license']})
    return p,parent,pm,source,selection,prior_hashes,refs


def build(output):
    p,parent,pm,source,selection,prior_hashes,refs=inputs()
    fp={'plan_sha256':sha(PLAN.read_bytes()),'selection_sha256':sha(SPANS.read_bytes()),'parent_manifest_sha256':sha(parent.read_bytes()),
        'prior_colour_manifests':prior_hashes,'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        old,_=frozen(output/'manifest.json')
        if old['input_fingerprint']!=fp:raise ValueError('Changed inputs need a new output version')
        if {x.name for x in output.iterdir()}!={'manifest.json'}|{e['path'] for e in old['outputs']}:raise ValueError('Output file set differs')
        print(json.dumps({'state':'unchanged_after_source_parent_prior_script_and_output_sha_verification','counts':old['counts']}));return
    context_id='uswds-colour-context-'+digest([p['repo'],p['revision'],sha(SPANS.read_bytes())])[:24]
    occurrences=[];knowledge={};seen=set();hits=[];rules=topics()
    for s in selection['source_spans']:
        path=s['source_path'];a,b=s['start'],s['end'];text=source[path][a:b]
        identity=(path,a,b)
        if identity in seen or sha(text.encode())!=s['exact_source_sha256']:raise ValueError('Repeated or changed original guidance span')
        seen.add(identity);oid='uswds-colour-guidance-occurrence-'+digest([p['repo'],p['revision'],path,a,b,sha(text.encode())])[:24]
        sid='uswds-colour-original-knowledge-'+digest([p['repo'],p['revision'],sha(text.encode())])[:24]
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':sid,'source_path':path,'source_kind':s['kind'],
            'source_span':span(source[path],a,b),'source_context_id':context_id})
        if sid not in knowledge:
            knowledge[sid]={'sample_id':sid,'text_original':text,'exact_text_sha256':sha(text.encode()),'source_occurrence_ids':[],
                'knowledge_kind':'original_attributed_publisher_statement_or_claim','source_context_id':context_id,
                'independently_verified_accessibility_health_or_aesthetic_claim':False,'universal_aesthetic_rule':False,
                'source_instructions_or_templates_executed':False,'human_preference_vote':False}
            for topic,label,pattern in rules:
                matches=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,text,re.I)]
                if matches:hits.append({'sample_id':sid,'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':matches,
                    'classification_is_independently_verified_semantics':False})
        knowledge[sid]['source_occurrence_ids'].append(oid)
    pages=[]
    for path in source:
        if not path.startswith('pages/'):continue
        text=source[path];title=re.search(r'(?m)^title: (.*)$',text);url=re.search(r'(?m)^permalink: (.*)$',text)
        if not title or not url:raise ValueError('Original page metadata missing')
        pages.append({'source_path':path,'title_original':title[1],'published_page_url':'https://designsystem.digital.gov'+url[1],
            'source_git_blob_sha':FILES[path][0],'source_sha256':sha(text.encode()),
            'selected_source_occurrence_ids':[r['occurrence_id'] for r in occurrences if r['source_path']==path]})
    state_scope=[r['occurrence_id'] for r in occurrences if r['source_kind']=='original_state_scope_condition' and
        'Each state token is drawn from a system' in source[r['source_path']][r['source_span']['unicode_start']:r['source_span']['unicode_end']]]
    if len(state_scope)!=1:raise ValueError('Expected explicit original state-to-system scope evidence')
    context={'context_id':context_id,'source_pages':pages,'guidance_occurrence_ids':[r['occurrence_id'] for r in occurrences],
        'state_default_system_scope_evidence_occurrence_ids':state_scope,
        'default_scope_for_other_sets_independently_established':False,'source_instructions_executed':False,
        'source_claims_independently_certified':False,'source_images_or_rendered_page_available':False}
    text=source['_data/tokens/color.yml'];rows=[];aliases={};definitions=collections.defaultdict(list);fields=0
    for r in colour_rows(text):
        group=r['group_path'];d=r['source_record_original'];keys=set(d)
        if group[0] not in ('basic','grayscale','required','state','theme','system') or len(group)!=(2 if group[0]=='system' else 1):raise ValueError('Unreviewed source set/group')
        if not {'token'}<keys<={'token','value','default','setting'} or any(not isinstance(v,str) for k,v in d.items() if k!='value'):raise ValueError('Unreviewed original colour fields/types')
        if not keys&{'value','default'}:raise ValueError('Missing original colour value or default')
        sid='uswds-colour-source-'+digest([p['repo'],p['revision'],group,r['source_row_index'],d])[:24]
        fs=[{k:v for k,v in f.items() if k not in ('start','end')}|{'source_span':span(text,f['start'],f['end'])} for f in r['source_fields']];fields+=len(fs)
        value_kind,rgb=value_projection(d);opaque=rgb is not None
        aid='opaque-srgb8-'+digest(rgb)[:24] if opaque else None
        row={'sample_id':sid,'source_path':'_data/tokens/color.yml','source_group_path':group,'source_row_index':r['source_row_index'],
            'source_record_original':d,'source_record_sha256':digest(d),'source_field_order':list(d),'source_fields':fs,
            'source_row_span':span(text,r['start'],r['end']),'source_context_id':context_id,'rgb8_from_source_hex':rgb,'rgb_value_id':aid,
            'value_kind':value_kind,
            'source_values_rewritten':False,'runtime_colour_resolution_verified':False,'human_preference_vote':False}
        rows.append(row)
        if 'value'in d:definitions[d['token']].append(row)
        if opaque:
            if aid not in aliases:aliases[aid]={'rgb_value_id':aid,'rgb8':rgb,'exact_srgb8_sha256':digest(rgb),'hex_lowercase':d['value'].lower(),
                'source_sample_ids':[],'exact_prior_value_refs':refs.get(tuple(rgb),[]),
                'equality_scope':'Opaque numeric 8-bit sRGB only; no role, licence, pixel, runtime or aesthetic equivalence is inferred.'}
            aliases[aid]['source_sample_ids'].append(sid)
    conflicts=[]
    for name,rr in definitions.items():
        values=list(dict.fromkeys(r['source_record_original']['value'] for r in rr))
        if len(values)>1:conflicts.append({'token_original':name,'candidate_source_sample_ids':[r['sample_id'] for r in rr],
            'distinct_source_values_original':values,'source_definitions_rewritten_or_selected':False,'conflict_scope':'Same literal token name in different original source sets/groups; runtime resolution is unverified.'})
    links=[]
    for row in rows:
        d=row['source_record_original']
        if 'default'not in d:continue
        candidates=definitions.get(d['default'],[]);values=list(dict.fromkeys(r['source_record_original']['value'] for r in candidates))
        is_state=row['source_group_path'][0]=='state';scoped=[r for r in candidates if r['source_group_path'][0]=='system'] if is_state else None
        if is_state and len(scoped)!=1:raise ValueError('State source target lacks an unambiguous documented system definition')
        selected=scoped[0]['sample_id'] if is_state else None
        links.append({'source_sample_id':row['sample_id'],'default_token_name_original':d['default'],
            'all_exact_name_value_definition_candidate_ids':[r['sample_id'] for r in candidates],
            'distinct_cross_scope_candidate_values_original':values,'documented_target_scope':'system' if is_state else None,
            'documented_scope_evidence_occurrence_ids':state_scope if is_state else [],'documented_scope_reference_target_id':selected,
            'resolution_state':'documented_system_source_reference_only' if is_state else 'cross_scope_value_conflict_no_target_selection' if len(values)>1 else 'literal_name_candidate_links_no_runtime_selection',
            'source_has_own_value':'value'in d,'own_value_original':d.get('value'),
            'own_value_matches_candidate_literals':None if 'value'not in d else [v for v in values if v==d['value']],
            'runtime_resolution_or_precedence_verified':False})
    counts={'source_colour_rows':len(rows),'source_scalar_fields':fields,'source_sets':len({r['source_group_path'][0] for r in rows}),
        'system_source_groups':len({tuple(r['source_group_path']) for r in rows if r['source_group_path'][0]=='system'}),
        'opaque_hex_value_occurrences':sum(r['rgb_value_id'] is not None for r in rows),'unique_opaque_rgb8_values':len(aliases),
        'special_non_rgb_value_occurrences':sum(r['value_kind']=='special_source_literal' for r in rows),
        'original_boolean_false_value_occurrences':sum(r['value_kind']=='source_boolean_false' for r in rows),'original_default_name_relationships':len(links),
        'documented_state_system_references':sum(r['documented_target_scope']=='system' for r in links),
        'cross_scope_conflict_default_relationships':sum(len(r['distinct_cross_scope_candidate_values_original'])>1 for r in links),
        'same_token_scoped_value_conflicts':len(conflicts),'selected_guidance_occurrences':len(occurrences),'unique_original_guidance_samples':len(knowledge),
        'literal_topic_hit_records':len(hits),'exact_prior_value_reference_links':sum(len(r['exact_prior_value_refs']) for r in aliases.values()),
        'rgb_values_matching_prior_indexes':sum(bool(r['exact_prior_value_refs']) for r in aliases.values())}
    m={'state':'original_scoped_colour_definitions_role_candidates_and_source_claims_prepared_offline',
        'source_repo':p['repo'],'source_revision':p['revision'],'plan':str(PLAN.relative_to(ROOT)),'selection':str(SPANS.relative_to(ROOT)),
        'parent_manifest':p['parent_manifest'],'input_fingerprint':fp,'sources':p['files'],'license':'CC0-1.0','attribution':pm['attribution'],
        'counts':counts,'source_set_row_counts':dict(collections.Counter(r['source_group_path'][0] for r in rows)),
        'new_download_bytes':0,'new_source_candidates':0,'new_independent_designs':0,'new_human_preference_votes':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed',
        'limitations':['Original source colour configuration and attributed statements only; source grade/contrast/readability/health/harmony claims are not independently certified or universal rules.',
            'All scoped definitions, source fields, quote lexemes, setting/value/default combinations and offsets remain original. Transparent and 22 boolean false values have no opaque RGB alias.',
            'All exact-name definition candidates are retained. State defaults reference the explicitly documented system scope while keeping cross-scope candidates; other sets receive no silently chosen target or runtime interpretation.',
            'The gray-90 scoped difference and both value/default fields of accent-warm-dark remain separate. No source correction, alias-chain execution or precedence assumption.',
            'RGB equality retains every role and source licence; it does not establish pixels, semantic equality, actual rendering, human votes or independent designs.',
            'No source instructions, images, designer contact, Liquid/Jekyll/Sass, grade/contrast formula or model-weight training is performed.']}
    files={n+'.jsonl':''.join(encode(r)+'\n' for r in rr).encode() for n,rr in [('source-colours',rows),('default-source-links',links),
        ('scoped-name-conflicts',conflicts),('rgb-aliases',list(aliases.values())),('guidance-knowledge',list(knowledge.values())),
        ('guidance-occurrences',occurrences),('guidance-context',[context]),('topic-index',hits)]}
    for name in ['SOURCE_LICENSE.md','ATTRIBUTION.txt']:files[name]=(parent.parent/name).read_bytes()
    if any(len(b)>2*1024**2 for b in files.values()):raise ValueError('Derived metadata needs bounded partitions')
    m['outputs']=[{'path':n,'bytes':len(b),'sha256':sha(b)} for n,b in files.items()];files['manifest.json']=(json.dumps(m,indent=2)+'\n').encode()
    if shutil.disk_usage(ROOT).free<6*1024**3+sum(map(len,files.values())):raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for n,b in files.items():(output/n).write_bytes(b)
    print(json.dumps({'state':m['state'],'counts':counts}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.output)
