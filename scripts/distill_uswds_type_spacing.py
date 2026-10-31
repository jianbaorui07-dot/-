#!/usr/bin/env python3
"""Distill original token targets and selected source conditions without evaluating templates."""
import argparse
import collections
import fcntl
import json
import re
import shutil
from pathlib import Path

from collect_uswds_type_spacing import ROOT,PLAN,FILES,reviewed_plan,collect
from collect_rico_train_metadata import checked
from distill_rico_annotation_metadata import digest,encode,sha
from distill_govuk_guidance import topics
from literal_token_yaml import token_rows

SPANS=ROOT/'intake/discovery/20261031-uswds-token-conditions-spans.json'
SCRIPTS=['distill_uswds_type_spacing.py','literal_token_yaml.py','collect_uswds_type_spacing.py',
    'collect_rico_train_metadata.py','distill_rico_annotation_metadata.py','distill_govuk_guidance.py','prepare_distillation.py']
PAGE_FOR={
    '_data/tokens/spacing.yml':'pages/design-tokens/spacing-units.md',
    '_data/tokens/typesetting/size.yml':'pages/design-tokens/typesetting/font-size.md',
    '_data/tokens/typesetting/line-height.yml':'pages/design-tokens/typesetting/line-height.md',
    '_data/tokens/typesetting/letterspacing.yml':'pages/design-tokens/typesetting/letterspacing.md',
    '_data/tokens/typesetting/measure.yml':'pages/design-tokens/typesetting/measure.md'}
OVERVIEW='pages/design-tokens/typesetting/overview.md'


def span(text,a,b):
    return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),
        'utf8_byte_end':len(text[:b].encode()),'exact_source_sha256':sha(text[a:b].encode())}


def inputs():
    p=reviewed_plan();collect(offline=True);cache=ROOT/p['cache'];r=json.loads((cache/'sources.json').read_text())
    if len(r)!=len(FILES) or {x['path'] for x in r}!=set(FILES):raise ValueError('Incomplete source text receipts')
    source={}
    for e in r:
        raw=(cache/e['git_blob_sha']).read_bytes();checked(raw,*FILES[e['path']])
        if sha(raw)!=e['sha256']:raise ValueError('Source text SHA differs')
        source[e['path']]=raw.decode()
    selection=json.loads(SPANS.read_text())
    if (selection['repo'],selection['revision'],selection['data_license'])!=(p['repo'],p['revision'],p['data_license']):
        raise ValueError('Original condition locators differ from source identity/grant')
    return p,r,source,selection


def build(output):
    p,receipts,source,selection=inputs()
    fp={'plan_sha256':sha(PLAN.read_bytes()),'condition_locator_sha256':sha(SPANS.read_bytes()),
        'source_receipts_sha256':sha((ROOT/p['cache']/'sources.json').read_bytes()),
        'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m=json.loads((output/'manifest.json').read_text())
        if m['input_fingerprint']!=fp:raise ValueError('Changed source inputs need a new output version')
        if {f.name for f in output.iterdir()}!={'manifest.json'}|{e['path'] for e in m['outputs']}:raise ValueError('Output file set differs')
        for e in m['outputs']:
            if Path(e['path']).name!=e['path']:raise ValueError('Output path leaves artifact')
            raw=(output/e['path']).read_bytes()
            if len(raw)!=e['bytes'] or sha(raw)!=e['sha256']:raise ValueError('Frozen output differs')
        print(json.dumps({'state':'unchanged_after_source_selection_script_and_output_sha_verification','counts':m['counts']}));return
    occurrences=[];knowledge={};pages=[];hits=[];seen=set();rules=topics()
    for spec in selection['source_spans']:
        path=spec['source_path'];a,b=spec['start'],spec['end'];text=source[path];original=text[a:b]
        identity=(path,a,b)
        if identity in seen or sha(original.encode())!=spec['exact_source_sha256']:raise ValueError('Repeated/changed condition span')
        seen.add(identity);sid='uswds-original-knowledge-'+digest([p['repo'],p['revision'],sha(original.encode())])[:24]
        oid='uswds-source-occurrence-'+digest([p['repo'],p['revision'],path,a,b,sha(original.encode())])[:24]
        headings=[]
        for h in re.finditer(r'(?m)^(#{1,6}) (.+)\n',text[:b]):
            if h.start()>a:break
            while headings and headings[-1]['level']>=len(h[1]):headings.pop()
            headings.append({'level':len(h[1]),'title_original':h[2],'source_span':span(text,h.start(),h.end())})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':sid,'source_path':path,'source_kind':spec['kind'],
            'source_span':span(text,a,b),'source_heading_context':headings,'source_specific_reference':True})
        if sid not in knowledge:
            knowledge[sid]={'sample_id':sid,'text_original':original,'exact_text_sha256':sha(original.encode()),
                'source_occurrence_ids':[],'universal_aesthetic_rule':False,'human_preference_vote':False,
                'source_templates_rendered_or_executed':False}
            for topic,label,pattern in rules:
                matches=[{'unicode_start':hit.start(),'unicode_end':hit.end(),'exact_match_original':hit.group()}
                         for hit in re.finditer(pattern,original,re.I)]
                if matches:
                    hits.append({'sample_id':sid,'topic':topic,'label':label,'rule_regex':pattern,
                        'literal_source_matches':matches,'method':'existing_prepare_distillation_literal_topic_rule',
                        'classification_is_independently_verified_semantics':False})
        knowledge[sid]['source_occurrence_ids'].append(oid)
    for path in source:
        if path not in set(PAGE_FOR.values())|{OVERVIEW}:continue
        text=source[path];title=re.search(r'(?m)^title: (.*)$',text);url=re.search(r'(?m)^permalink: (.*)$',text)
        if not title or not url:raise ValueError('Original page metadata missing')
        pages.append({'source_path':path,'title_original':title[1],'published_page_url':'https://designsystem.digital.gov'+url[1],
            'source_sha256':sha(text.encode()),'source_git_blob_sha':FILES[path][0],
            'selected_source_occurrence_ids':[r['occurrence_id'] for r in occurrences if r['source_path']==path],
            'scope':'Selected original leads, usage notes and normalization conditions only; not full prose coverage or a rendered page.'})
    rows=[];row_fields=0
    for path,page in PAGE_FOR.items():
        text=source[path]
        for r in token_rows(text):
            original=r['source_record_original'];keys=set(original);theme=path.endswith('/size.yml') and r['group_path']==['theme']
            if keys!=({'token','default'} if theme else {'token','value'} | ({'usage'} if 'usage'in original else set()) | ({'conversion'} if 'conversion'in original else set())):
                raise ValueError('Unreviewed source token row fields')
            if 'usage'in original and path not in ('_data/tokens/typesetting/measure.yml','_data/tokens/typesetting/line-height.yml'):raise ValueError('Unexpected usage field context')
            if 'conversion'in original and path!='_data/tokens/spacing.yml':raise ValueError('Unexpected conversion field context')
            sid='uswds-token-sample-'+digest([p['repo'],p['revision'],path,r['group_path'],r['source_row_index'],original])[:24]
            fields=[{k:v for k,v in f.items() if k not in ('start','end')}|{'source_span':span(text,f['start'],f['end'])} for f in r['source_fields']]
            row_fields+=len(fields)
            context=[o['occurrence_id'] for o in occurrences if o['source_path'] in (page,OVERVIEW)]
            rows.append({'sample_id':sid,'source_path':path,'source_group_path':r['group_path'],'source_row_index':r['source_row_index'],
                'source_record_original':original,'source_record_sha256':digest(original),'source_field_order':list(original),
                'source_fields':fields,'source_row_span':span(text,r['start'],r['end']),
                'source_context_occurrence_ids':context,'source_page':page,
                'value_semantics':'Original theme default reference' if theme else 'Original source target/token value; retain units and normalization conditions',
                'numeric_or_unit_values_rewritten':False,'universal_typography_or_spacing_rule':False,'human_preference_vote':False})
    system={encode(r['source_record_original']['token']):r for r in rows if r['source_path'].endswith('/size.yml') and r['source_group_path']==['system']}
    links=[]
    for r in rows:
        if r['source_path'].endswith('/size.yml') and r['source_group_path']==['theme']:
            target=system.get(encode(r['source_record_original']['default']))
            if target is None:raise ValueError('Original theme default has no exact typed system token')
            links.append({'theme_sample_id':r['sample_id'],'original_default_value':r['source_record_original']['default'],
                'system_sample_id':target['sample_id'],'system_target_value_original':target['source_record_original']['value'],
                'relation':'Exact typed original theme default to system token; not a final rendered font size',
                'normalization_and_root_settings_context_required':True})
    claims=[]
    for page,claimed in [('pages/design-tokens/typesetting/font-size.md',{'system':21,'theme':9}),
        ('pages/design-tokens/typesetting/letterspacing.md',{'rows':6}),('pages/design-tokens/typesetting/line-height.md',{'rows':6}),
        ('pages/design-tokens/typesetting/measure.md',{'rows':6})]:
        token_path=next(k for k,v in PAGE_FOR.items() if v==page);actual=[r for r in rows if r['source_path']==token_path]
        lead=next(o for o in occurrences if o['source_path']==page and o['source_kind']=='frontmatter_lead_value')
        observed=dict(collections.Counter(r['source_group_path'][0] for r in actual)) if 'system'in claimed else {'rows':len(actual)}
        claims.append({'source_page':page,'claim_source_occurrence_id':lead['occurrence_id'],'publisher_claimed':claimed,
            'actual_selected_source_rows':observed,'claimed_and_observed_counts_equal':claimed==observed,
            'explanation_of_different_counts':None,'source_rows_or_claim_rewritten':False})
    counts={'source_token_rows':len(rows),'source_scalar_fields':row_fields,'source_token_files':len(PAGE_FOR),
        'selected_guidance_occurrences':len(occurrences),'unique_original_guidance_samples':len(knowledge),
        'source_guidance_pages':len(pages),'literal_topic_hit_records':len(hits),'exact_theme_default_links':len(links),
        'publisher_claim_records':len(claims),'claim_source_count_differences_retained':sum(not r['claimed_and_observed_counts_equal'] for r in claims)}
    m={'state':'original_token_targets_and_normalization_conditions_prepared','source_repo':p['repo'],'source_revision':p['revision'],
        'plan':str(PLAN.relative_to(ROOT)),'condition_selection':str(SPANS.relative_to(ROOT)),'sources':receipts,'input_fingerprint':fp,
        'license':'CC0-1.0','attribution':'U.S. Web Design System documentation project and contributors; no government endorsement is implied.',
        'counts':counts,'source_file_row_counts':dict(collections.Counter(r['source_path'] for r in rows)),
        'new_source_candidates':0,'new_independent_designs':0,'new_human_preference_votes':0,'new_download_bytes':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed',
        'limitations':['This is selected original token/condition knowledge, not the complete website, original visual assets, human votes or model training.',
            'The bounded reader supports only the reviewed grouped lists and scalar fields; it never loads YAML object constructors, anchors, aliases, Liquid, Sass or HTML.',
            'Original quoted tokens, numeric types, absence, empty/null values, negative units and spelling are retained with raw scalar lexemes and offsets.',
            'Font px and line-height values are source target/reference values; family normalization, root/user settings and rem output conditions remain linked.',
            'All four publisher count statements remain separate from actual row counts. Different counts are retained without assuming an author error or exclusion rule.',
            'No font/image/logo assets or third-party rights are inferred from the original documentation-project CC0 grant.']}
    records=[('token-samples',rows),('guidance-knowledge',list(knowledge.values())),('guidance-occurrences',occurrences),
        ('source-pages',pages),('theme-default-links',links),('publisher-claims',claims),('topic-index',hits)]
    files={name+'.jsonl':''.join(encode(r)+'\n' for r in values).encode() for name,values in records}
    files['SOURCE_LICENSE.md']=source['LICENSE.md'].encode();files['ATTRIBUTION.txt']=(m['attribution']+'\n'+
        f"Source: https://github.com/{p['repo']}/tree/{p['revision']}\nOriginal content: CC0 1.0; patent/trademark and other third-party rights remain separate.\n").encode()
    if any(len(b)>2*1024**2 for b in files.values()):raise ValueError('Metadata needs bounded partitions')
    m['outputs']=[{'path':n,'bytes':len(b),'sha256':sha(b)} for n,b in files.items()]
    files['manifest.json']=(json.dumps(m,indent=2)+'\n').encode()
    if shutil.disk_usage(ROOT).free<6*1024**3+sum(map(len,files.values())):raise RuntimeError('Cloud disk reserve reached')
    output.mkdir(parents=True)
    for name,raw in files.items():(output/name).write_bytes(raw)
    print(json.dumps({'state':m['state'],'counts':counts}))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.output)
