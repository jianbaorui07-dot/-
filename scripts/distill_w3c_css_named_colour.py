#!/usr/bin/env python3
"""Offline formal CSS colour cells and scoped prior-source reconciliation."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_color_structured as context

ROOT=Path(__file__).resolve().parents[1]
PLAN_SHA='c7a0f26f0634c6215680903eaea735b4870f0c049c2e03ae5fb892dabe80a81d'
OUTPUT='catalog/distilled/w3c-css-color4/named-colour-metadata-001'
SCRIPTS=['distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py']


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def code(value):return context.code(value)
def digest(value):return sha(code(value).encode())
def fold(value):return value.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))


def prior_cells(kind,row):
    if kind=='auric':name=row['source_cells_original']['name'];rgb=row['rgb8_from_source_literal']
    else:
        value=row['source_color_original'];name=value['name'];rgb=row['rgb8_from_source_hex'] if kind=='colour-website' else value['rgb']
    if type(name)is not str or type(rgb)is not list or len(rgb)!=3 or not all(type(v)is int and 0<=v<=255 for v in rgb):raise ValueError('Preserve exact prior opaque numeric RGB types')
    return name,rgb


def parse_table(text,selector):
    a,b=selector['unicode_start'],selector['unicode_end'];table=text[a:b]
    if sha(table.encode())!=selector['source_raw_table_sha256'] or (len(text[:a].encode()),len(text[:b].encode()))!=(selector['utf8_byte_start'],selector['utf8_byte_end']):raise ValueError('Qualified formal source table bytes differ')
    if (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(selector['source_start_line'],selector['source_end_line']):raise ValueError('Original table line evidence differs')
    if not table.startswith(selector['source_table_opening_original']) or not table.endswith('</table>') or selector['opaque_table_statement_original'] not in text[:a]:raise ValueError('Original opaque named-colour table identity differs')
    body=table.index('<tbody>')+len('<tbody>');rows=[]
    pattern=re.compile(r'\s*<td style="background:([a-z]+)">&nbsp;<td style="background:(#[0-9a-f]{6})">&nbsp;<th scope=row><dfn>([a-z]+)</dfn><td>(#[0-9a-f]{6})<td>(\d+) (\d+) (\d+)\s*')
    for match in re.finditer(r'<tr>(.*?)(?=<tr>|</table>)',table[body:],re.S):
        cells=pattern.fullmatch(match[1])
        if not cells:raise ValueError('Unexpected literal source cell/omitted-tag row structure')
        swatch_name,swatch_hex,name,hx,r,g,bv=cells.groups();rgb=[int(r),int(g),int(bv)]
        if swatch_name!=name or swatch_hex!=hx or rgb!=list(bytes.fromhex(hx[1:])) or not all(0<=v<=255 for v in rgb):raise ValueError('Source name/hex/decimal/swatch literals disagree')
        row_start=a+body+match.start();row_end=a+body+match.end();content_start=a+body+match.start(1)
        fields={label:context.source_span(text,content_start+cells.start(index),content_start+cells.end(index)) for label,index in [('name',3),('hex',4),('r',5),('g',6),('b',7)]}
        rows.append({'source_row_zero_based':len(rows),'source_name_original':name,'source_hex_original':hx,'source_decimal_RGB_tokens_original':[r,g,bv],
            'rgb8_from_original_decimal_cells':rgb,'source_row_span':context.source_span(text,row_start,row_end),'source_token_spans':fields})
    if len(rows)!=148 or len({r['source_name_original'] for r in rows})!=148 or len({tuple(r['rgb8_from_original_decimal_cells']) for r in rows})!=139:raise ValueError('Qualified formal name/RGB population differs')
    triples=[(r['source_name_original'],r['source_hex_original'],r['source_decimal_RGB_tokens_original']) for r in rows]
    if digest(triples)!=selector['ordered_original_name_hex_decimal_token_triples_sha256']:raise ValueError('Original cell token/order fingerprint differs')
    return rows


def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Use the exact accepted formal colour reconciliation plan')
    p=read(plan_path)
    if (p['maximum_new_download_bytes'],p['maximum_source_document_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,524288,786432,6442450944,8589934592):raise ValueError('Fixed bounded offline source/output/reserve scope differs')
    bp,docs,text,base,source_prefix,units=context.inputs(ROOT/'intake/discovery/20261102-w3c-css-color4-structured-004-plan.json')
    for key in ('repo','revision','document_path','document_title_original','document_status_original','data_license','cache','files','legal_grant_source','full_notice'):
        if p[key]!=bp[key]:raise ValueError('Fixed document source/data grant differs')
    anchor=ROOT/p['execution_anchor_manifest'];am,ag=context.earlier.original.frozen(anchor)
    if sha(anchor.read_bytes())!=p['execution_anchor_manifest_sha256']:raise ValueError('Accepted document-context anchor differs')
    for name,h in am['input_fingerprint']['scripts'].items():
        if Path(name).name!=name or sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted anchor adapter differs')
    source_prefix[str(anchor.relative_to(ROOT))]=sha(anchor.read_bytes())
    previous={};previous_fps={}
    if set(p['prior_colour_scopes'])!={'auric','colour-website','colour-dictionary'}:raise ValueError('Qualified prior colour scope differs')
    for kind,entry in p['prior_colour_scopes'].items():
        path=ROOT/entry['manifest'];m,g=context.earlier.original.frozen(path)
        if sha(path.read_bytes())!=entry['manifest_sha256'] or m['license']!=entry['license_original'] or m['attribution']!=entry['attribution_original']:raise ValueError('Prior colour output/data grant/attribution differs')
        for name,h in m['script_sha256'].items():
            if Path(name).name!=name or sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Frozen prior colour adapter differs')
        records=g[entry['member']]
        if len(records)!=entry['source_rows'] or len({r['sample_id'] for r in records})!=len(records):raise ValueError('Prior source records/IDs differ')
        for row in records:prior_cells(kind,row)
        previous[kind]=(m,g,records);previous_fps[entry['manifest']]=sha(path.read_bytes())
    return p,text,docs,base,source_prefix,previous,previous_fps,parse_table(text,p['source_table_selector'])


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve()
    if output!=ROOT/OUTPUT:raise ValueError('Keep the exact new formal-colour metadata version path')
    p,text,docs,base,source_prefix,previous,previous_fps,raw_rows=inputs(plan_path)
    fp={'plan_sha256':sha(plan_path.read_bytes()),'accepted_W3C_source_manifests':source_prefix,'prior_colour_manifests':previous_fps,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed input/source/grant/scripts need a new version')
        print(json.dumps({'state':'unchanged_after_complete_formal_cells_prior_colour_sources_notices_anchor_plan_scripts_and_output_sha_verification','counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('Follow latest accepted exact formal-colour plan')
    facts=[];aliases=collections.defaultdict(list)
    for row in raw_rows:
        rgb=row['rgb8_from_original_decimal_cells'];rh=digest(['sRGB8',rgb]);kid='css-named-colour-'+digest([p['repo'],p['revision'],p['document_path'],'named-colors',row['source_name_original'],row['source_row_span']['exact_source_sha256']])[:24]
        fact={**row,'sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_document_path':p['document_path'],'source_document_sha256':p['files'][p['document_path']]['sha256'],
            'source_section_id_original':'named-colors','source_document_status_original':'ED','exact_srgb8_sha256':rh,'alpha_scope':'opaque_named_colour_table_only','swatch_styles_or_source_programs_executed':False,'human_preference_vote':False,'new_independent_colour_or_design_claimed':False}
        facts.append(fact);aliases[tuple(rgb)].append(fact)
    rgb_aliases=[];value_links=[];comparisons=[];conflicts=[];comparison_counts={};auric_exact=0
    name_map={r['source_name_original']:r for r in facts}
    for kind,(m,g,records) in previous.items():
        same=different=rgb_matches=0
        for row in records:
            label,rgb=prior_cells(kind,row);normalized=fold(label)
            ref={'scope':kind,'manifest':p['prior_colour_scopes'][kind]['manifest'],'sample_id':row['sample_id'],'source_row':row['source_row']}
            if tuple(rgb) in aliases:rgb_matches+=1
            if normalized not in name_map:continue
            formal=name_map[normalized];equal=rgb==formal['rgb8_from_original_decimal_cells'];same+=equal;different+=not equal
            cid='css-colour-name-comparison-'+digest([formal['sample_id'],ref])[:24]
            comparisons.append({'comparison_id':cid,'formal_colour_sample_id':formal['sample_id'],'prior_source_ref':ref,'prior_label_original':label,'ASCII_folded_label_lookup_only':normalized,
                'formal_rgb8':formal['rgb8_from_original_decimal_cells'],'prior_rgb8':rgb,'exact_numeric_RGB_equal':equal,'different_RGB_with_same_folded_label':not equal,'distinct_source_records_merged_by_name':False,'human_preference_relation':False})
            if not equal:conflicts.append({'comparison_id':cid,'formal_colour_sample_id':formal['sample_id'],'prior_source_ref':ref,'label_lookup':normalized,'resolution':'Keep both scoped source values; no correction, name-based merge or licence/identity inference.'})
        comparison_counts[kind]={'exact_ASCII_folded_name_and_RGB_matches':same,'same_ASCII_folded_name_different_RGB_source_occurrences':different,'source_rows_with_any_exact_formal_RGB':rgb_matches}
        if kind=='auric':auric_exact=same
    for rgb,records in sorted(aliases.items()):
        rh=digest(['sRGB8',list(rgb)]);rgb_aliases.append({'exact_srgb8_sha256':rh,'rgb8':list(rgb),'formal_colour_sample_ids':[r['sample_id'] for r in records],'formal_names_original':[r['source_name_original'] for r in records],'numeric_alias_only_no_name_or_source_identity_merge':True})
        refs=[]
        for kind,(_,_,prior_rows) in previous.items():
            for row in prior_rows:
                label,value=prior_cells(kind,row)
                if tuple(value)==rgb:refs.append({'scope':kind,'manifest':p['prior_colour_scopes'][kind]['manifest'],'sample_id':row['sample_id'],'source_row':row['source_row']})
        value_links.append({'exact_srgb8_sha256':rh,'exact_prior_source_refs':refs,'relation_kind':'identical_opaque_sRGB8_numeric_value_only','independent_designs_or_human_preferences_inferred':False})
    if comparison_counts!=p['preflight_not_yet_materialized']['prior_source_comparisons'] or auric_exact!=148 or len(conflicts)!=20:raise ValueError('Qualified source reuse/scoped name comparison differs')
    auric_rgbs={tuple(prior_cells('auric',r)[1]) for r in previous['auric'][2]};new_rgbs=len(set(aliases)-auric_rgbs)
    if new_rgbs!=0:raise ValueError('The qualified existing formal RGB set must not be counted new')
    repository_notice=docs['LICENSE.md'].decode();full_notice=(ROOT/p['full_notice']['cache']).read_text()
    notice=('CSS Color Module Level4 opaque named-colour table metadata.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'#named-colors\nDerivative changes: literal name/hex/decimal cell selection, numeric RGB conversion, provenance and exact prior-value/scoped-label relationship indices. Original cell strings are unchanged; no swatch styles or programs execute. Standalone repository notice line-end whitespace is normalized; exact original notice is retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in repository_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+full_notice)
    licence=[{'scope':'formal_W3C_document_table','license_original':p['data_license'],'source_repo':p['repo'],'source_revision':p['revision'],'repository_original_notice_text':repository_notice,'full_official_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'relicenses_other_sources_or_native_artwork':False}]
    upstream=['Exact prior-colour source references and numeric/label comparisons added; prior source records remain unchanged. Grants remain separate and no human ranking or native image permission is inferred. Standalone notice line endings and trailing blank lines are normalized; the exact original MIT notice is retained in license-context.jsonl.\n']
    for kind,(m,g,records) in previous.items():
        entry=p['prior_colour_scopes'][kind];original_mit=g.get('SOURCE_LICENSE.txt') if kind=='colour-dictionary' else None
        item={'scope':kind,'manifest':entry['manifest'],'manifest_sha256':entry['manifest_sha256'],'license_original':m['license'],'attribution_original':m['attribution'],'prior_source_records_rewritten':False,'relicensed_by_W3C_document_grant':False}
        if original_mit is not None:item['full_original_MIT_notice_text']=original_mit
        licence.append(item)
        upstream.append('\n'+kind+'\nManifest: '+entry['manifest']+'\nLicence: '+m['license']+'\nAttribution: '+json.dumps(m['attribution'],ensure_ascii=False)+'\n')
        if m['license']=='CC-BY-4.0':upstream.append('Licence URL: https://creativecommons.org/licenses/by/4.0/\n')
        if original_mit is not None:upstream.append('\n'.join(line.rstrip() for line in original_mit.splitlines())+'\n')
    groups={'formal-colour-facts.jsonl':facts,'rgb-aliases.jsonl':rgb_aliases,'prior-rgb-links.jsonl':value_links,'scoped-name-comparisons.jsonl':comparisons,'scoped-name-conflicts.jsonl':conflicts,'license-context.jsonl':licence}
    data={name:''.join(code(row)+'\n' for row in records).encode() for name,records in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();data['UPSTREAM-ATTRIBUTIONS.txt']=(''.join(upstream).rstrip('\n')+'\n').encode()
    counts={'formal_opaque_named_colour_assertions':len(facts),'unique_exact_formal_sRGB8_values':len(aliases),'formal_RGB_alias_groups_with_multiple_names':sum(len(v)>1 for v in aliases.values()),'formal_Auric_exact_name_RGB_reuse_relations':auric_exact,'prior_RGB_source_occurrences_linked':sum(len(r['exact_prior_source_refs']) for r in value_links),'ASCII_folded_name_source_comparisons':len(comparisons),'same_folded_name_different_RGB_source_occurrences':len(conflicts),'new_exact_RGB_values_relative_Auric':new_rgbs,'new_original_aesthetic_knowledge_or_human_preference_samples':0}
    m={'state':'formal_CSS_named_colour_cells_and_scoped_prior_colour_reconciliation_prepared','source_repo':p['repo'],'source_revision':p['revision'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'prior_source_comparison_counts':comparison_counts,'new_network_bytes':0,'new_independent_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Formal colour output/cloud reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,raw in data.items():(ready/name).write_bytes(raw)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);parser.add_argument('--offline',action='store_true',required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
