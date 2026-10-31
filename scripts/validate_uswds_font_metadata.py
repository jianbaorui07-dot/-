#!/usr/bin/env python3
"""Independent complete source fields and reverse typed-reference/name-index audit."""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path

from validate_uswds_type_spacing import value,validate as validate_parent

ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(v):return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def span(t,a,b):return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(t[:a].encode()),'utf8_byte_end':len(t[:b].encode()),'exact_source_sha256':sha(t[a:b].encode())}
def key(v):return (type(v).__name__,json.dumps(v,ensure_ascii=False))


def frozen(path):
    m=json.loads(path.read_text());groups={}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];raw=(path.parent/e['path']).read_bytes();assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        if e['path'].endswith('.jsonl'):groups[e['path']]=[json.loads(l) for l in raw.splitlines()]
    return m,groups


def source_rows(text,base=False):
    headers=list(re.finditer(r'(?m)^(font|type|role|system|theme):\n',text));counts=collections.Counter();result=[]
    blocks=[re.fullmatch(r'normal: [^\n]+\n',text)] if base else list(re.finditer(r'(?m)^ *- token: [^\n]*\n(?:^ +(?:name|stack-name|stack|normal|default|value): [^\n]*\n)*',text))
    assert all(blocks);coverage=set()
    for m in blocks+headers:coverage.update(range(m.start(),m.end()))
    assert all(ch.isspace() or i in coverage for i,ch in enumerate(text))
    for m in blocks:
        previous=[h for h in headers if h.start()<m.start()];group=[previous[-1][1]] if previous else []
        i=counts[tuple(group)];counts[tuple(group)]+=1;data={};fields=[];offset=m.start()
        for line in m.group().splitlines(keepends=True):
            f=re.fullmatch(r' *(?:- )?(token|name|stack-name|stack|normal|default|value): ([^\n]*)\n',line);assert f
            v,kind,style=value(f[2]);assert f[1] not in data;data[f[1]]=v
            fields.append({'name':f[1],'scalar_kind':kind,'quote_style':style,'source_lexeme':f[2],
                'source_span':span(text,offset+f.start(2),offset+f.end(2))});offset+=len(line)
        result.append({'source_group_path':group,'source_row_index':i,'source_record_original':data,
            'source_field_order':list(data),'source_fields':fields,'source_row_span':span(text,m.start(),m.end())})
    return result


def validate(output):
    m,g=frozen(output/'manifest.json');fp=m['input_fingerprint'];plan_path=ROOT/m['plan'];assert sha(plan_path.read_bytes())==fp['plan_sha256'];p=json.loads(plan_path.read_text())
    parent_path=ROOT/m['parent_manifest'];assert sha(parent_path.read_bytes())==fp['parent_manifest_sha256'];parent,pg=frozen(parent_path)
    parent_result=validate_parent(parent_path.parent);assert parent_result['all_source_plan_selection_script_license_and_output_hashes_verified']
    for n,h in fp['scripts'].items():assert Path(n).name==n and sha((ROOT/'scripts'/n).read_bytes())==h
    assert (m['source_repo'],m['source_revision'],m['license'])==(p['repo'],p['revision'],p['data_license']) and m['sources']==p['files']
    context=[r['occurrence_id'] for r in pg['guidance-occurrences.jsonl'] if r['source_path'].endswith('/overview.md')]
    rows=g['source-metadata.jsonl'];by_id={r['sample_id']:r for r in rows};assert len(by_id)==len(rows);checked_rows=0;fields=0
    for path,e in p['files'].items():
        raw=(ROOT/p['cache']/e['git_blob_sha']).read_bytes()
        assert len(raw)==e['bytes'] and sha(raw)==e['sha256'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==e['git_blob_sha']
        expected=source_rows(raw.decode(),path.endswith('/meta.yml'));actual=[r for r in rows if r['source_path']==path];assert len(actual)==len(expected)
        for r,x in zip(actual,expected):
            for k,v in x.items():assert r[k]==v
            assert all(type(r['source_record_original'][k]) is type(v) for k,v in x['source_record_original'].items())
            assert r['sample_id']=='uswds-font-metadata-'+digest([p['repo'],p['revision'],path,x['source_group_path'],x['source_row_index'],x['source_record_original']])[:24]
            assert r['source_record_sha256']==digest(x['source_record_original']) and r['source_context_occurrence_ids']==context
            assert r['source_configuration_only'] and not r['independently_measured_font_metrics'] and not r['native_font_bytes_or_version_verified']
            assert not r['universal_aesthetic_rule'] and not r['human_preference_vote'];checked_rows+=1;fields+=len(x['source_fields'])
    assert checked_rows==len(rows)
    classify=lambda suffix,group:[r for r in rows if r['source_path'].endswith('/'+suffix+'.yml') and r['source_group_path']==group]
    fonts=classify('family',['font']);types=classify('family',['type']);roles=classify('family',['role']);stacks=classify('stack',[])
    weight_system=classify('weight',['system']);weight_theme=classify('weight',['theme']);base=classify('meta',[]);assert len(base)==1
    expected_edges=[]
    for r in rows:
        d=r['source_record_original'];group=r['source_group_path'];path=r['source_path']
        if path.endswith('/family.yml') and group==['font']:
            field,targets,kind='stack',stacks,'font_fallback_stack_reference'
            expected_edges.append({'source_sample_id':r['sample_id'],'source_field':'normal','source_value_original':d['normal'],
                'target_sample_id':base[0]['sample_id'],'target_field':'normal','target_value_original':base[0]['source_record_original']['normal'],
                'relation_kind':'original_font_and_base_normal_parameters','relation_state':'source_configuration_parameters_only',
                'formula_evaluated':False,'independent_font_measurement':False})
        elif path.endswith('/family.yml') and group==['type']:field,targets,kind='default',fonts,'type_default_font_reference'
        elif path.endswith('/family.yml') and group==['role']:field,targets,kind='default',types,'role_default_type_reference'
        elif path.endswith('/weight.yml') and group==['theme']:field,targets,kind='default',weight_system,'theme_default_weight_reference'
        else:continue
        disabled=type(d[field])is bool and d[field] is False
        candidates=[] if disabled else [t for t in targets if key(t['source_record_original']['token'])==key(d[field])]
        assert len(candidates)==(0 if disabled else 1)
        expected_edges.append({'source_sample_id':r['sample_id'],'source_field':field,'source_value_original':d[field],
            'target_sample_id':None if disabled else candidates[0]['sample_id'],'relation_kind':kind,
            'relation_state':'explicit_boolean_false_no_target' if disabled else 'exact_typed_source_token_reference',
            'value_rewritten':False,'native_font_or_rendered_output_equivalence_inferred':False})
    edges=g['typed-source-links.jsonl'];actual=[digest(e) for e in edges];expected=[digest(e) for e in expected_edges]
    assert len(actual)==len(set(actual)) and sorted(actual)==sorted(expected)
    prior_names=collections.defaultdict(list);prior_paths={'catalog/distilled/font-knowledge/manifest.json'}|{f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1,78)}
    assert set(fp['prior_font_manifests'])==prior_paths
    for path,h in fp['prior_font_manifests'].items():
        mf=ROOT/path;assert sha(mf.read_bytes())==h;_,prior_groups=frozen(mf)
        file='font-families.jsonl' if mf.parent.name=='font-knowledge' else 'family-profiles.jsonl'
        for r in prior_groups[file]:prior_names[r['name']].append({'profile_id':r['profile_id'],'path':str((mf.parent/file).relative_to(ROOT)),
            'record_sha256':digest(r),'exact_name_original':r['name'],'source_manifest':path,'source_license_label':r['license'],
            'font_bytes_or_version_equivalence_verified':False})
    expected_links=[]
    for r in fonts:
        name=r['source_record_original']['name']
        for ref in prior_names[name]:expected_links.append({'source_sample_id':r['sample_id'],'exact_source_name_original':name,
            'prior_profile_ref':ref,'equality_scope':'Exact original family-name string only; font bytes, version, metrics, licence scope and rendering equivalence are not established.'})
    old_links=g['prior-family-name-links.jsonl'];assert sorted(map(digest,old_links))==sorted(map(digest,expected_links))
    counts={'source_metadata_rows':len(rows),'source_scalar_fields':fields,'source_font_entries':len(fonts),'source_type_defaults':len(types),
        'source_role_defaults':len(roles),'source_fallback_stacks':len(stacks),'source_weight_system_rows':len(weight_system),
        'source_weight_theme_rows':len(weight_theme),'source_base_normal_rows':len(base),'typed_source_relationships':len(edges),
        'explicit_false_default_relationships':sum(e['relation_state']=='explicit_boolean_false_no_target' for e in edges),
        'exact_prior_family_name_links':len(old_links),'source_font_entries_matching_prior_names':len({e['source_sample_id'] for e in old_links})}
    assert counts==m['counts'] and m['attribution']==parent['attribution'] and m['license']==parent['license']=='CC0-1.0'
    for name in ['SOURCE_LICENSE.md','ATTRIBUTION.txt']:assert (output/name).read_bytes()==(parent_path.parent/name).read_bytes()
    assert m['new_download_bytes']==m['new_source_candidates']==m['new_independent_designs']==m['new_human_preference_votes']==m['formal_font_profiles_promoted']==0
    assert not m['raw_material_counters_advanced'] and m['model_training']=='not_performed'
    return {'counts_checked':counts,'all_original_fields_scalar_types_quote_lexemes_absence_and_source_offsets_verified':True,
        'independent_complete_source_regex_csv_decimal_reconstruction':True,'all_typed_relationships_reverse_checked_with_false_distinct_from_zero':True,
        'all_exact_prior_family_name_references_and_no_fuzzy_substitution_verified':True,
        'all_source_parent_prior_script_license_and_output_hashes_verified':True,'network_requests_performed':0,
        'font_binaries_downloaded':0,'source_templates_or_normalization_formulas_executed':False,
        'raw_material_counters_advanced':False,'model_training':'not_performed'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
    r=validate(a.output);a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
