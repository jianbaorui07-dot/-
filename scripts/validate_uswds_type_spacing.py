#!/usr/bin/env python3
"""Independent source reconstruction using regex row coverage, CSV quoting and Decimal values."""
import argparse
import ast
import collections
import csv
import decimal
import hashlib
import io
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(v):return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def span(t,a,b):return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(t[:a].encode()),'utf8_byte_end':len(t[:b].encode()),'exact_source_sha256':sha(t[a:b].encode())}


def value(lex):
    if lex.startswith("'"):
        cells=next(csv.reader(io.StringIO(lex),delimiter='\x1f',quotechar="'",doublequote=True,strict=True))
        assert len(cells)==1;return cells[0],'string','single_quoted'
    if lex.startswith('"'):return json.loads(lex),'string','double_quoted'
    if lex in ('','~','null','Null','NULL'):return None,'null','plain'
    if lex in ('true','false'):return lex=='true','boolean','plain'
    try:
        n=decimal.Decimal(lex)
        assert n.is_finite()
        return (int(n),'integer','plain') if re.fullmatch('-?(?:0|[1-9][0-9]*)',lex) else (float(n),'number','plain')
    except decimal.InvalidOperation:return lex,'string','plain'


def rows_from_source(t):
    matches=list(re.finditer(r'(?m)^ *- token: [^\n]*(?:\n|$)(?:^ +(?:value|default|usage|conversion): [^\n]*(?:\n|$))*',t))
    group_matches=list(re.finditer(r'(?m)^( *)([A-Za-z][A-Za-z0-9-]*):\n',t))
    coverage=set()
    for m in matches+group_matches:coverage.update(range(m.start(),m.end()))
    assert all(c.isspace() or i in coverage for i,c in enumerate(t))
    counts=collections.Counter();results=[]
    for m in matches:
        stack=[]
        for g in group_matches:
            if g.start()>m.start():break
            while stack and stack[-1][0]>=len(g[1]):stack.pop()
            stack.append((len(g[1]),g[2]))
        group=[g[1] for g in stack];index=counts[tuple(group)];counts[tuple(group)]+=1
        fields=[];data={};offset=m.start()
        for line in m.group().splitlines(keepends=True):
            f=re.fullmatch(r' *(?:- )?(token|value|default|usage|conversion): ([^\n]*)(?:\n|$)',line);assert f
            v,kind,style=value(f[2]);assert f[1] not in data;data[f[1]]=v
            fields.append({'name':f[1],'scalar_kind':kind,'quote_style':style,'source_lexeme':f[2],
                'source_span':span(t,offset+f.start(2),offset+f.end(2))})
            offset+=len(line)
        results.append({'source_group_path':group,'source_row_index':index,'source_record_original':data,
            'source_field_order':list(data),'source_fields':fields,'source_row_span':span(t,m.start(),m.end())})
    return results


def validate(output):
    m=json.loads((output/'manifest.json').read_text());fp=m['input_fingerprint'];plan_path=ROOT/m['plan'];assert sha(plan_path.read_bytes())==fp['plan_sha256']
    p=json.loads(plan_path.read_text());selection_path=ROOT/m['condition_selection'];assert sha(selection_path.read_bytes())==fp['condition_locator_sha256']
    selection=json.loads(selection_path.read_text());cache=ROOT/p['cache'];receipt_path=cache/'sources.json';assert sha(receipt_path.read_bytes())==fp['source_receipts_sha256']
    receipts=json.loads(receipt_path.read_text());assert receipts==m['sources'] and len(receipts)==len(p['files']) and {r['path'] for r in receipts}==set(p['files'])
    source={}
    for r in receipts:
        e=p['files'][r['path']];raw=(cache/e['git_blob_sha']).read_bytes()
        assert (r['repo'],r['revision'])==(p['repo'],p['revision'])
        assert len(raw)==r['bytes']==e['bytes'] and sha(raw)==r['sha256'] and r['git_blob_sha']==e['git_blob_sha']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob_sha']
        source[r['path']]=raw.decode()
    assert (m['source_repo'],m['source_revision'],m['license'])==(p['repo'],p['revision'],p['data_license'])
    for name,expected in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==expected
    groups={}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];raw=(output/e['path']).read_bytes();assert len(raw)==e['bytes'] and sha(raw)==e['sha256'] and len(raw)<=2*1024**2
        if e['path'].endswith('.jsonl'):groups[e['path']]=[json.loads(line) for line in raw.splitlines()]
    assert (output/'SOURCE_LICENSE.md').read_text()==source['LICENSE.md'] and 'worldwide through the CC0 1.0 Universal public domain dedication.' in source['LICENSE.md']
    assert (output/'ATTRIBUTION.txt').read_text().startswith(m['attribution']+'\n') and p['revision'] in (output/'ATTRIBUTION.txt').read_text()
    knowledge=groups['guidance-knowledge.jsonl'];occ=groups['guidance-occurrences.jsonl'];by_sid={r['sample_id']:r for r in knowledge};by_oid={r['occurrence_id']:r for r in occ}
    assert len(by_sid)==len(knowledge) and len(by_oid)==len(occ)==len(selection['source_spans'])
    links=collections.defaultdict(list)
    for spec,o in zip(selection['source_spans'],occ):
        t=source[spec['source_path']];a,b=spec['start'],spec['end'];original=t[a:b];assert sha(original.encode())==spec['exact_source_sha256']
        sid='uswds-original-knowledge-'+digest([p['repo'],p['revision'],sha(original.encode())])[:24]
        oid='uswds-source-occurrence-'+digest([p['repo'],p['revision'],spec['source_path'],a,b,sha(original.encode())])[:24]
        assert o['occurrence_id']==oid and o['knowledge_sample_id']==sid and o['source_span']==span(t,a,b)
        assert o['source_path']==spec['source_path'] and o['source_kind']==spec['kind'] and o['source_specific_reference']
        headings=[]
        for h in re.finditer(r'(?m)^(#{1,6}) (.+)\n',t):
            if h.start()>a:break
            while headings and headings[-1]['level']>=len(h[1]):headings.pop()
            headings.append({'level':len(h[1]),'title_original':h[2],'source_span':span(t,h.start(),h.end())})
        assert o['source_heading_context']==headings
        k=by_sid[sid];assert k['text_original']==original and k['exact_text_sha256']==sha(original.encode())
        assert not k['universal_aesthetic_rule'] and not k['human_preference_vote'] and not k['source_templates_rendered_or_executed'];links[sid].append(oid)
    for k in knowledge:assert k['source_occurrence_ids']==links[k['sample_id']]
    assert len({k['exact_text_sha256'] for k in knowledge})==len(knowledge)
    pages=groups['source-pages.jsonl'];assert len(pages)==6
    for page in pages:
        path=page['source_path'];t=source[path]
        assert page['title_original']==re.search(r'(?m)^title: (.*)$',t)[1]
        assert page['published_page_url']=='https://designsystem.digital.gov'+re.search(r'(?m)^permalink: (.*)$',t)[1]
        assert page['source_sha256']==sha(t.encode()) and page['source_git_blob_sha']==p['files'][path]['git_blob_sha']
        assert page['selected_source_occurrence_ids']==[o['occurrence_id'] for o in occ if o['source_path']==path]
    mapping={'spacing':'spacing-units','size':'typesetting/font-size','line-height':'typesetting/line-height','letterspacing':'typesetting/letterspacing','measure':'typesetting/measure'}
    rows=groups['token-samples.jsonl'];expected_count=0;fields=0;index=0;file_counts={}
    for path,t in source.items():
        if not path.endswith('.yml'):continue
        expected=rows_from_source(t);file_counts[path]=len(expected);page='pages/design-tokens/'+mapping[Path(path).stem]+'.md'
        actual=[r for r in rows if r['source_path']==path];assert len(actual)==len(expected)
        for r,e in zip(actual,expected):
            index+=1;fields+=len(e['source_fields'])
            for key,v in e.items():assert r[key]==v
            # Check runtime scalar types as well as values (bool/int and quoted numbers stay distinct).
            assert all(type(r['source_record_original'][key]) is type(v) for key,v in e['source_record_original'].items())
            assert r['source_path']==path and r['source_record_sha256']==digest(e['source_record_original'])
            assert r['sample_id']=='uswds-token-sample-'+digest([p['repo'],p['revision'],path,e['source_group_path'],e['source_row_index'],e['source_record_original']])[:24]
            assert r['source_page']==page and r['source_context_occurrence_ids']==[o['occurrence_id'] for o in occ if o['source_path'] in (page,'pages/design-tokens/typesetting/overview.md')]
            assert not r['numeric_or_unit_values_rewritten'] and not r['universal_typography_or_spacing_rule'] and not r['human_preference_vote']
        expected_count+=len(expected)
    assert index==expected_count==len(rows) and len({r['sample_id'] for r in rows})==len(rows) and m['source_file_row_counts']==file_counts
    by_id={r['sample_id']:r for r in rows};defaults=groups['theme-default-links.jsonl'];themes=[r for r in rows if r['source_group_path']==['theme']]
    assert len(defaults)==len(themes)==9
    for r,d in zip(themes,defaults):
        target=by_id[d['system_sample_id']];v=r['source_record_original']['default'];token=target['source_record_original']['token']
        assert type(v)==type(token) and v==token==d['original_default_value']
        assert d['theme_sample_id']==r['sample_id'] and target['source_group_path']==['system']
        assert d['system_target_value_original']==target['source_record_original']['value'] and d['normalization_and_root_settings_context_required']
        assert 'not a final rendered font size' in d['relation']
    claims=groups['publisher-claims.jsonl'];assert len(claims)==4
    for c in claims:
        o=by_oid[c['claim_source_occurrence_id']];lead=by_sid[o['knowledge_sample_id']]['text_original']
        assert o['source_path']==c['source_page'] and o['source_kind']=='frontmatter_lead_value'
        selected=[r for r in rows if r['source_page']==c['source_page']]
        if 'font-size.md' in c['source_page']:
            assert 'nine regularized theme tokens drawn from 21 system tokens' in lead
            assert c['publisher_claimed']=={'system':21,'theme':9};actual=dict(collections.Counter(r['source_group_path'][0] for r in selected))
        else:
            assert re.search(r'USWDS has 6 ',lead) and c['publisher_claimed']=={'rows':6};actual={'rows':len(selected)}
        assert c['actual_selected_source_rows']==actual and c['claimed_and_observed_counts_equal']==(c['publisher_claimed']==actual)
        assert c['explanation_of_different_counts'] is None and not c['source_rows_or_claim_rewritten']
    tree=ast.parse((ROOT/'scripts/prepare_distillation.py').read_text());rules=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets))
    expected_hits=[]
    for k in knowledge:
        for topic,label,pattern in rules:
            matches=[{'unicode_start':n.start(),'unicode_end':n.end(),'exact_match_original':n.group()} for n in re.finditer(pattern,k['text_original'],re.I)]
            if matches:expected_hits.append({'sample_id':k['sample_id'],'topic':topic,'label':label,'rule_regex':pattern,
                'literal_source_matches':matches,'method':'existing_prepare_distillation_literal_topic_rule','classification_is_independently_verified_semantics':False})
    assert groups['topic-index.jsonl']==expected_hits
    counts={'source_token_rows':len(rows),'source_scalar_fields':fields,'source_token_files':len(file_counts),'selected_guidance_occurrences':len(occ),
        'unique_original_guidance_samples':len(knowledge),'source_guidance_pages':len(pages),'literal_topic_hit_records':len(expected_hits),
        'exact_theme_default_links':len(defaults),'publisher_claim_records':len(claims),'claim_source_count_differences_retained':sum(not c['claimed_and_observed_counts_equal'] for c in claims)}
    assert m['counts']==counts and m['new_source_candidates']==m['new_independent_designs']==m['new_human_preference_votes']==m['new_download_bytes']==0
    assert not m['raw_material_counters_advanced'] and m['model_training']=='not_performed'
    return {'counts_checked':counts,'complete_token_line_coverage_fields_scalar_types_lexemes_units_and_offsets_verified':True,
        'independent_regex_csv_decimal_source_reconstruction':True,'all_original_guidance_conditions_and_page_contexts_verified':True,
        'all_exact_typed_theme_system_links_claim_counts_and_literal_topic_matches_verified':True,
        'all_source_plan_selection_script_license_and_output_hashes_verified':True,'network_requests_performed':0,
        'source_yaml_liquid_sass_or_html_executed':False,'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    result=validate(a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
