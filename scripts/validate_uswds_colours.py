#!/usr/bin/env python3
"""Independent complete scalar/source, scoped-reference and numeric-alias audit."""
import argparse
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

from validate_uswds_type_spacing import value
from validate_uswds_font_metadata import validate as validate_parent
from validate_govuk_colours import leaves,rgb

ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(v):return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def span(t,a,b):return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(t[:a].encode()),'utf8_byte_end':len(t[:b].encode()),'exact_source_sha256':sha(t[a:b].encode())}
def pointer(parts):return '/'+'/'.join(str(p).replace('~','~0').replace('/','~1') for p in parts)


def frozen(path):
    m=json.loads(path.read_text());groups={}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];raw=(path.parent/e['path']).read_bytes();assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        if e['path'].endswith('.jsonl'):groups[e['path']]=[json.loads(l) for l in raw.splitlines()]
    return m,groups


def original_rows(t):
    headers=list(re.finditer(r'(?m)^( *)([a-z][a-z0-9-]*):\n',t))
    matches=list(re.finditer(r'(?m)^ *- token: [^\n]*\n(?:^ +(?:value|default|setting): [^\n]*\n)*',t));coverage=set()
    for m in headers+matches:coverage.update(range(m.start(),m.end()))
    assert all(c.isspace() or i in coverage for i,c in enumerate(t))
    results=[];counts=collections.Counter()
    for m in matches:
        stack=[]
        for h in headers:
            if h.start()>m.start():break
            while stack and stack[-1][0]>=len(h[1]):stack.pop()
            stack.append((len(h[1]),h[2]))
        group=[p[1] for p in stack];index=counts[tuple(group)];counts[tuple(group)]+=1;data={};fields=[];offset=m.start()
        for line in m.group().splitlines(keepends=True):
            f=re.fullmatch(r' *(?:- )?(token|value|default|setting): ([^\n]*)\n',line);assert f
            v,kind,style=value(f[2]);assert f[1] not in data;data[f[1]]=v
            fields.append({'name':f[1],'scalar_kind':kind,'quote_style':style,'source_lexeme':f[2],
                'source_span':span(t,offset+f.start(2),offset+f.end(2))});offset+=len(line)
        results.append({'source_group_path':group,'source_row_index':index,'source_record_original':data,
            'source_field_order':list(data),'source_fields':fields,'source_row_span':span(t,m.start(),m.end())})
    return results


def validate(output):
    m,g=frozen(output/'manifest.json');fp=m['input_fingerprint'];pp=ROOT/m['plan'];assert sha(pp.read_bytes())==fp['plan_sha256'];p=json.loads(pp.read_text())
    selection_path=ROOT/m['selection'];assert sha(selection_path.read_bytes())==fp['selection_sha256'];selection=json.loads(selection_path.read_text())
    parent_path=ROOT/m['parent_manifest'];assert sha(parent_path.read_bytes())==fp['parent_manifest_sha256'];parent,_=frozen(parent_path)
    assert validate_parent(parent_path.parent)['all_source_parent_prior_script_license_and_output_hashes_verified']
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    assert (m['source_repo'],m['source_revision'],m['license'])==(p['repo'],p['revision'],p['data_license']) and m['sources']==p['files']
    source={}
    for path,e in p['files'].items():
        raw=(ROOT/p['cache']/e['git_blob_sha']).read_bytes();assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==e['git_blob_sha'];source[path]=raw.decode()
    contexts=g['guidance-context.jsonl'];assert len(contexts)==1;c=contexts[0]
    cid='uswds-colour-context-'+digest([p['repo'],p['revision'],sha(selection_path.read_bytes())])[:24];assert c['context_id']==cid
    occ=g['guidance-occurrences.jsonl'];knowledge=g['guidance-knowledge.jsonl'];by_sid={r['sample_id']:r for r in knowledge};by_oid={r['occurrence_id']:r for r in occ}
    assert len(by_sid)==len(knowledge) and len(by_oid)==len(occ)==len(selection['source_spans']);linked=collections.defaultdict(list)
    for s,o in zip(selection['source_spans'],occ):
        t=source[s['source_path']];a,b=s['start'],s['end'];original=t[a:b];assert sha(original.encode())==s['exact_source_sha256']
        sid='uswds-colour-original-knowledge-'+digest([p['repo'],p['revision'],sha(original.encode())])[:24]
        oid='uswds-colour-guidance-occurrence-'+digest([p['repo'],p['revision'],s['source_path'],a,b,sha(original.encode())])[:24]
        assert o=={'occurrence_id':oid,'knowledge_sample_id':sid,'source_path':s['source_path'],'source_kind':s['kind'],'source_span':span(t,a,b),'source_context_id':cid}
        k=by_sid[sid];assert k['text_original']==original and k['exact_text_sha256']==sha(original.encode()) and k['source_context_id']==cid
        assert k['knowledge_kind']=='original_attributed_publisher_statement_or_claim'
        assert not k['independently_verified_accessibility_health_or_aesthetic_claim'] and not k['universal_aesthetic_rule']
        assert not k['source_instructions_or_templates_executed'] and not k['human_preference_vote'];linked[sid].append(oid)
    for r in knowledge:assert r['source_occurrence_ids']==linked[r['sample_id']]
    assert c['guidance_occurrence_ids']==[r['occurrence_id'] for r in occ]
    assert not c['default_scope_for_other_sets_independently_established'] and not c['source_instructions_executed']
    assert not c['source_claims_independently_certified'] and not c['source_images_or_rendered_page_available']
    assert len(c['source_pages'])==3
    for page in c['source_pages']:
        path=page['source_path'];t=source[path]
        assert page['title_original']==re.search(r'(?m)^title: (.*)$',t)[1] and page['published_page_url']=='https://designsystem.digital.gov'+re.search(r'(?m)^permalink: (.*)$',t)[1]
        assert page['source_git_blob_sha']==p['files'][path]['git_blob_sha'] and page['source_sha256']==sha(t.encode())
        assert page['selected_source_occurrence_ids']==[r['occurrence_id'] for r in occ if r['source_path']==path]
    scope=[r['occurrence_id'] for r in occ if r['source_kind']=='original_state_scope_condition' and 'Each state token is drawn from a system' in by_sid[r['knowledge_sample_id']]['text_original']]
    assert len(scope)==1 and scope==c['state_default_system_scope_evidence_occurrence_ids']
    rows=g['source-colours.jsonl'];expected=original_rows(source['_data/tokens/color.yml']);assert len(rows)==len(expected)
    by_id={r['sample_id']:r for r in rows};assert len(by_id)==len(rows);definitions=collections.defaultdict(list);alias_ids=collections.defaultdict(list);fields=0
    for r,e in zip(rows,expected):
        for k,v in e.items():assert r[k]==v
        d=e['source_record_original'];assert all(type(r['source_record_original'][k]) is type(v) for k,v in d.items())
        sid='uswds-colour-source-'+digest([p['repo'],p['revision'],e['source_group_path'],e['source_row_index'],d])[:24]
        assert r['sample_id']==sid and r['source_record_sha256']==digest(d) and r['source_context_id']==cid and r['source_path']=='_data/tokens/color.yml'
        assert not r['source_values_rewritten'] and not r['runtime_colour_resolution_verified'] and not r['human_preference_vote'];fields+=len(e['source_fields'])
        if 'value' not in d:kind,channels='default_token_reference_only',None
        elif type(d['value'])is bool and d['value']is False:kind,channels='source_boolean_false',None
        elif d['value']=='transparent':kind,channels='special_source_literal',None
        else:kind,channels='opaque_hex_literal',rgb(d['value'])
        assert r['value_kind']==kind and r['rgb8_from_source_hex']==channels
        assert r['rgb_value_id']==('opaque-srgb8-'+digest(channels)[:24] if channels is not None else None)
        if 'value'in d:definitions[d['token']].append(r)
        if channels is not None:alias_ids[tuple(channels)].append(sid)
    expected_conflicts=[]
    for name,rr in definitions.items():
        vals=list(dict.fromkeys(r['source_record_original']['value'] for r in rr))
        if len(vals)>1:expected_conflicts.append({'token_original':name,'candidate_source_sample_ids':[r['sample_id'] for r in rr],
            'distinct_source_values_original':vals,'source_definitions_rewritten_or_selected':False,
            'conflict_scope':'Same literal token name in different original source sets/groups; runtime resolution is unverified.'})
    assert g['scoped-name-conflicts.jsonl']==expected_conflicts
    defaults=g['default-source-links.jsonl'];source_defaults=[r for r in rows if 'default'in r['source_record_original']];assert len(defaults)==len(source_defaults)
    for row,link in zip(source_defaults,defaults):
        d=row['source_record_original'];candidates=definitions[d['default']];vals=list(dict.fromkeys(r['source_record_original']['value'] for r in candidates));state=row['source_group_path'][0]=='state'
        scoped=[r for r in candidates if r['source_group_path'][0]=='system'] if state else None
        assert not state or len(scoped)==1
        assert link=={'source_sample_id':row['sample_id'],'default_token_name_original':d['default'],
            'all_exact_name_value_definition_candidate_ids':[r['sample_id'] for r in candidates],'distinct_cross_scope_candidate_values_original':vals,
            'documented_target_scope':'system' if state else None,'documented_scope_evidence_occurrence_ids':scope if state else [],
            'documented_scope_reference_target_id':scoped[0]['sample_id'] if state else None,
            'resolution_state':'documented_system_source_reference_only' if state else 'cross_scope_value_conflict_no_target_selection' if len(vals)>1 else 'literal_name_candidate_links_no_runtime_selection',
            'source_has_own_value':'value'in d,'own_value_original':d.get('value'),
            'own_value_matches_candidate_literals':None if 'value'not in d else [v for v in vals if v==d['value']],
            'runtime_resolution_or_precedence_verified':False}
    prior_files={'radix-colors':{'color-scales.jsonl'},'auric-contrast/knowledge-001':{'source-colors.jsonl'},
        'colour-dictionary/metadata-001':{'colors.jsonl'},'colour-website/metadata-001':{'colors.jsonl','palettes.jsonl'},'govuk-guidance/colours-001':{'source-colours.jsonl'}}
    assert set(fp['prior_colour_manifests'])=={f'catalog/distilled/{n}/manifest.json' for n in prior_files};prior_refs=collections.defaultdict(list)
    for path,h in fp['prior_colour_manifests'].items():
        mf=ROOT/path;assert sha(mf.read_bytes())==h;prior,pg=frozen(mf);name=path.removeprefix('catalog/distilled/').removesuffix('/manifest.json')
        for file in prior_files[name]:
            for row in pg[file]:
                if name=='radix-colors' and (row['alpha_variant'] or row['color_space']!='srgb'):continue
                for parts,v in leaves(row):
                    if name=='radix-colors':allowed=len(parts)==3 and parts[0]=='steps' and isinstance(parts[1],int) and parts[2]=='original_value'
                    elif name=='auric-contrast/knowledge-001':allowed=parts==('source_cells_original','hex')
                    elif name=='govuk-guidance/colours-001':allowed=parts==('source_record_original','colour')
                    elif file=='palettes.jsonl':allowed=len(parts)==3 and parts[0]=='members_in_source_slot_order' and isinstance(parts[1],int) and parts[2]=='hex_original'
                    else:allowed=parts==('source_color_original','hex')
                    if allowed:prior_refs[tuple(rgb(v))].append({'path':str((mf.parent/file).relative_to(ROOT)),
                        'record_id':row.get('sample_id',row.get('scale_id',row.get('occurrence_id'))),'record_sha256':digest(row),
                        'value_json_pointer':pointer(parts),'hex_original':v,'source_manifest':path,'source_license':prior['license']})
    aliases=g['rgb-aliases.jsonl'];assert len(aliases)==len(alias_ids) and len({tuple(r['rgb8']) for r in aliases})==len(aliases)
    for a in aliases:
        channels=a['rgb8'];assert a['source_sample_ids']==alias_ids[tuple(channels)] and rgb(a['hex_lowercase'])==channels
        assert a['exact_srgb8_sha256']==digest(channels) and a['rgb_value_id']=='opaque-srgb8-'+digest(channels)[:24]
        actual=list(map(digest,a['exact_prior_value_refs']));assert len(actual)==len(set(actual)) and sorted(actual)==sorted(map(digest,prior_refs[tuple(channels)]))
        assert 'no role, licence, pixel, runtime or aesthetic equivalence' in a['equality_scope']
    tree=ast.parse((ROOT/'scripts/prepare_distillation.py').read_text());rules=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPICS' for t in n.targets));hits=[]
    for k in knowledge:
        for topic,label,pattern in rules:
            matches=[{'unicode_start':h.start(),'unicode_end':h.end(),'exact_match_original':h.group()} for h in re.finditer(pattern,k['text_original'],re.I)]
            if matches:hits.append({'sample_id':k['sample_id'],'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':matches,'classification_is_independently_verified_semantics':False})
    assert hits==g['topic-index.jsonl']
    counts={'source_colour_rows':len(rows),'source_scalar_fields':fields,'source_sets':len({r['source_group_path'][0] for r in rows}),
        'system_source_groups':len({tuple(r['source_group_path']) for r in rows if r['source_group_path'][0]=='system'}),
        'opaque_hex_value_occurrences':sum(r['rgb_value_id']is not None for r in rows),'unique_opaque_rgb8_values':len(aliases),
        'special_non_rgb_value_occurrences':sum(r['value_kind']=='special_source_literal' for r in rows),
        'original_boolean_false_value_occurrences':sum(r['value_kind']=='source_boolean_false' for r in rows),'original_default_name_relationships':len(defaults),
        'documented_state_system_references':sum(r['documented_target_scope']=='system' for r in defaults),
        'cross_scope_conflict_default_relationships':sum(len(r['distinct_cross_scope_candidate_values_original'])>1 for r in defaults),
        'same_token_scoped_value_conflicts':len(expected_conflicts),'selected_guidance_occurrences':len(occ),'unique_original_guidance_samples':len(knowledge),
        'literal_topic_hit_records':len(hits),'exact_prior_value_reference_links':sum(len(r['exact_prior_value_refs']) for r in aliases),
        'rgb_values_matching_prior_indexes':sum(bool(r['exact_prior_value_refs']) for r in aliases)}
    assert counts==m['counts'] and m['source_set_row_counts']==dict(collections.Counter(r['source_group_path'][0] for r in rows))
    assert m['license']==parent['license']=='CC0-1.0' and m['attribution']==parent['attribution']
    for name in ['SOURCE_LICENSE.md','ATTRIBUTION.txt']:assert (output/name).read_bytes()==(parent_path.parent/name).read_bytes()
    assert m['new_download_bytes']==m['new_source_candidates']==m['new_independent_designs']==m['new_human_preference_votes']==0
    assert not m['raw_material_counters_advanced'] and m['model_training']=='not_performed'
    return {'counts_checked':counts,'complete_original_token_scalar_types_lexemes_units_and_offsets_independently_reconstructed':True,
        'all_scoped_conflicts_default_candidates_and_documented_state_scope_links_verified':True,
        'all_false_and_transparent_values_excluded_from_opaque_rgb_aliases':True,
        'all_rgb_aliases_and_prior_source_value_references_independently_checked':True,
        'all_attributed_original_guidance_claims_contexts_and_literal_topic_matches_verified':True,
        'all_source_parent_prior_script_license_and_output_hashes_verified':True,'network_requests_performed':0,
        'source_instructions_templates_or_contrast_formulas_executed':False,'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    r=validate(a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
