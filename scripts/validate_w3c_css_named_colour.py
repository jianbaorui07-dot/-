#!/usr/bin/env python3
"""Independent event-parser audit of literal CSS cells and scoped prior colours."""
import argparse
import collections
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

import validate_w3c_css_color_structured as prior_context

ROOT=Path(__file__).resolve().parents[1]
PLAN_SHA='c7a0f26f0634c6215680903eaea735b4870f0c049c2e03ae5fb892dabe80a81d'
MEMBERS={'formal-colour-facts.jsonl','rgb-aliases.jsonl','prior-rgb-links.jsonl','scoped-name-comparisons.jsonl','scoped-name-conflicts.jsonl','license-context.jsonl','LICENSE-NOTICE.txt','UPSTREAM-ATTRIBUTIONS.txt'}


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes(),object_pairs_hook=prior_context.earlier.first.unique)
def canonical(value):return prior_context.earlier.first.canonical(value)
def digest(value):return sha(canonical(value).encode())
def fold(value):return value.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))


class Cells(HTMLParser):
    """Read implicit HTML cells using events, never evaluating swatch attributes."""
    def __init__(self,raw,base):
        super().__init__(convert_charrefs=False);self.raw=raw;self.base=base;self.starts=[0]+[m.end() for m in re.finditer('\n',raw)]
        self.body=False;self.current=None;self.column=-1;self.rows=[];self.in_name=False

    def absolute_index(self):
        line,column=self.getpos();return self.base+self.starts[line-1]+column

    def close_row(self):
        if self.current is not None:
            assert self.column==4 and set(self.current['tokens'])=={'name','hex','r','g','b'}
            self.current['end']=self.absolute_index();self.rows.append(self.current);self.current=None

    def handle_starttag(self,tag,attrs):
        assert tag in {'table','thead','tbody','tr','th','td','dfn'}
        if tag=='tbody':self.body=True
        if not self.body:return
        if tag=='tr':self.close_row();self.current={'start':self.absolute_index(),'tokens':{},'styles':{}};self.column=-1
        elif tag in {'td','th'}:
            assert self.current is not None;self.column+=1
            values=dict(attrs)
            if self.column in (0,1):self.current['styles'][self.column]=values['style']
            elif self.column==2:assert tag=='th' and values=={'scope':'row'}
            else:assert not values and self.column<=4
        elif tag=='dfn':assert self.column==2;self.in_name=True

    def handle_endtag(self,tag):
        if tag=='dfn':self.in_name=False
        elif tag=='table':self.close_row()
        elif tag not in {'thead','tbody','td','th','tr'}:raise AssertionError('Unexpected formal source closing tag')

    def handle_entityref(self,name):
        assert name=='nbsp' and (not self.body or self.column in (0,1))

    def handle_data(self,data):
        if not self.body or self.current is None or not data.strip():return
        assert self.column in (2,3,4)
        offset=self.absolute_index()
        if self.column in (2,3):
            label='name' if self.column==2 else 'hex';assert self.column!=2 or self.in_name
            match=re.fullmatch(r'([a-z]+)\s*' if label=='name' else r'(#[0-9a-f]{6})\s*',data);assert match
            assert label not in self.current['tokens'];self.current['tokens'][label]=(match[1],offset+match.start(1),offset+match.end(1))
        else:
            match=re.fullmatch(r'(\d+) (\d+) (\d+)\s*',data);assert match
            for i,label in enumerate(('r','g','b'),1):self.current['tokens'][label]=(match[i],offset+match.start(i),offset+match.end(i))

    def handle_comment(self,data):raise AssertionError('No source comments belong in the fixed formal table')
    def handle_decl(self,decl):raise AssertionError('No source declarations evaluated')


def frozen(mf):
    m=read(mf);assert {x.name for x in mf.parent.iterdir()}=={'manifest.json'}|{e['path'] for e in m['outputs']}
    assert len(m['outputs'])==len({e['path'] for e in m['outputs']});groups={}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];path=mf.parent/e['path'];raw=path.read_bytes()
        assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        groups[e['path']]=prior_context.earlier.first.checked_jsonl(path,e) if path.suffix=='.jsonl' else raw.decode()
    return m,groups


def prior_value(kind,row):
    if kind=='auric':name=row['source_cells_original']['name'];rgb=row['rgb8_from_source_literal']
    else:
        cell=row['source_color_original'];name=cell['name'];rgb=row['rgb8_from_source_hex'] if kind=='colour-website' else cell['rgb']
    assert type(name)is str and type(rgb)is list and len(rgb)==3 and all(type(v)is int and 0<=v<=255 for v in rgb)
    return name,rgb


def validate(output):
    output=output.resolve();mf=output/'manifest.json';m,g=frozen(mf);fp=m['input_fingerprint']
    assert {e['path'] for e in m['outputs']}==MEMBERS
    assert m['state']=='formal_CSS_named_colour_cells_and_scoped_prior_colour_reconciliation_prepared'
    ppath=ROOT/m['plan'];assert sha(ppath.read_bytes())==fp['plan_sha256']==PLAN_SHA;p=read(ppath)
    assert (m['source_repo'],m['source_revision'],m['data_license'])==(p['repo'],p['revision'],'W3C Software and Document License (2023)')
    assert (p['maximum_new_download_bytes'],p['maximum_source_document_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,524288,786432,6442450944,8589934592)
    assert set(fp)=={'plan_sha256','accepted_W3C_source_manifests','prior_colour_manifests','scripts'}
    assert set(fp['scripts'])=={'distill_w3c_css_named_colour.py','distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    # Independent cumulative source/grant/notice/previous-artifact validation, not a producer call.
    prior_context.validate((ROOT/p['execution_anchor_manifest']).parent)
    assert sha((ROOT/p['execution_anchor_manifest']).read_bytes())==p['execution_anchor_manifest_sha256']
    source_manifests=[f'catalog/distilled/w3c-css-color4/original-{v:03}/manifest.json' for v in (1,2)]+p['accepted_CSS_source_passage_manifests']
    assert set(fp['accepted_W3C_source_manifests'])==set(source_manifests)
    for name in source_manifests:assert sha((ROOT/name).read_bytes())==fp['accepted_W3C_source_manifests'][name]
    parent=read(ROOT/'catalog/iteration-20261102-w3c-css-color4-structured-004.json')
    assert parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==PLAN_SHA
    original_plan=ROOT/p['original_document_plan'];assert sha(original_plan.read_bytes())==p['original_document_plan_sha256']==prior_context.earlier.first.PLAN_SHA
    bp=read(original_plan)
    for key in ('repo','revision','document_path','document_title_original','document_status_original','data_license','cache','files','legal_grant_source','full_notice'):assert p[key]==bp[key]
    doc=(ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_bytes();assert sha(doc)==p['files'][p['document_path']]['sha256'];text=doc.decode()
    s=p['source_table_selector'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end'])
    assert sha(raw.encode())==s['source_raw_table_sha256'] and (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
    assert raw.startswith(s['source_table_opening_original']) and raw.endswith('</table>')
    assert text.index('<h3 id="named-colors">')<a<b<text.index('<h3 id="css-system-colors"')
    assert s['opaque_table_statement_original'] in text[text.index('<h3 id="named-colors">'):a]
    parser=Cells(raw,a);parser.feed(raw);parser.close();assert len(parser.rows)==148
    facts=[];names=set();by_rgb=collections.defaultdict(list);triples=[]
    for i,row in enumerate(parser.rows):
        values=row['tokens'];name=values['name'][0];hx=values['hex'][0];decimal=[values[k][0] for k in ('r','g','b')];rgb=list(map(int,decimal))
        assert name not in names;names.add(name);assert all(0<=v<=255 for v in rgb) and rgb==list(bytes.fromhex(hx[1:]))
        assert row['styles']=={0:'background:'+name,1:'background:'+hx}
        rs=prior_context.span(text,row['start'],row['end']);spans={label:prior_context.span(text,item[1],item[2]) for label,item in values.items()}
        rh=digest(['sRGB8',rgb]);kid='css-named-colour-'+digest([p['repo'],p['revision'],p['document_path'],'named-colors',name,rs['exact_source_sha256']])[:24]
        fact={'source_row_zero_based':i,'source_name_original':name,'source_hex_original':hx,'source_decimal_RGB_tokens_original':decimal,'rgb8_from_original_decimal_cells':rgb,'source_row_span':rs,'source_token_spans':spans,'sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_document_path':p['document_path'],'source_document_sha256':p['files'][p['document_path']]['sha256'],'source_section_id_original':'named-colors','source_document_status_original':'ED','exact_srgb8_sha256':rh,'alpha_scope':'opaque_named_colour_table_only','swatch_styles_or_source_programs_executed':False,'human_preference_vote':False,'new_independent_colour_or_design_claimed':False}
        facts.append(fact);by_rgb[tuple(rgb)].append(fact);triples.append((name,hx,decimal))
    assert digest(triples)==s['ordered_original_name_hex_decimal_token_triples_sha256'] and len(by_rgb)==139
    assert g['formal-colour-facts.jsonl']==facts
    for row in g['formal-colour-facts.jsonl']:
        assert type(row['source_row_zero_based'])is int and all(type(v)is int for v in row['rgb8_from_original_decimal_cells'])
        for key in ('swatch_styles_or_source_programs_executed','human_preference_vote','new_independent_colour_or_design_claimed'):assert row[key] is False
    previous={};source_counts={};comparisons=[];conflicts=[];name_map={r['source_name_original']:r for r in facts}
    assert set(p['prior_colour_scopes'])=={'auric','colour-website','colour-dictionary'}
    assert set(fp['prior_colour_manifests'])=={e['manifest'] for e in p['prior_colour_scopes'].values()}
    for kind,e in p['prior_colour_scopes'].items():
        path=ROOT/e['manifest'];pm,pg=frozen(path);assert sha(path.read_bytes())==e['manifest_sha256']==fp['prior_colour_manifests'][e['manifest']]
        assert pm['license']==e['license_original'] and pm['attribution']==e['attribution_original']
        for script,h in pm['script_sha256'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==h
        records=pg[e['member']];assert len(records)==e['source_rows'] and len({r['sample_id'] for r in records})==len(records);previous[kind]=(pm,pg,records)
        same=different=rgb_matches=0
        for row in records:
            label,rgb=prior_value(kind,row);lookup=fold(label);ref={'scope':kind,'manifest':e['manifest'],'sample_id':row['sample_id'],'source_row':row['source_row']}
            if tuple(rgb) in by_rgb:rgb_matches+=1
            if lookup not in name_map:continue
            formal=name_map[lookup];equal=rgb==formal['rgb8_from_original_decimal_cells'];same+=equal;different+=not equal;cid='css-colour-name-comparison-'+digest([formal['sample_id'],ref])[:24]
            comparisons.append({'comparison_id':cid,'formal_colour_sample_id':formal['sample_id'],'prior_source_ref':ref,'prior_label_original':label,'ASCII_folded_label_lookup_only':lookup,'formal_rgb8':formal['rgb8_from_original_decimal_cells'],'prior_rgb8':rgb,'exact_numeric_RGB_equal':equal,'different_RGB_with_same_folded_label':not equal,'distinct_source_records_merged_by_name':False,'human_preference_relation':False})
            if not equal:conflicts.append({'comparison_id':cid,'formal_colour_sample_id':formal['sample_id'],'prior_source_ref':ref,'label_lookup':lookup,'resolution':'Keep both scoped source values; no correction, name-based merge or licence/identity inference.'})
        source_counts[kind]={'exact_ASCII_folded_name_and_RGB_matches':same,'same_ASCII_folded_name_different_RGB_source_occurrences':different,'source_rows_with_any_exact_formal_RGB':rgb_matches}
    assert source_counts==p['preflight_not_yet_materialized']['prior_source_comparisons']==m['prior_source_comparison_counts']
    assert g['scoped-name-comparisons.jsonl']==comparisons and g['scoped-name-conflicts.jsonl']==conflicts
    for row in g['scoped-name-comparisons.jsonl']:
        assert all(type(x)is int for x in row['formal_rgb8']+row['prior_rgb8'])
        assert type(row['exact_numeric_RGB_equal'])is bool and type(row['different_RGB_with_same_folded_label'])is bool
        assert row['distinct_source_records_merged_by_name'] is False and row['human_preference_relation'] is False
    aliases=[];links=[]
    for rgb,records in sorted(by_rgb.items()):
        rh=digest(['sRGB8',list(rgb)]);aliases.append({'exact_srgb8_sha256':rh,'rgb8':list(rgb),'formal_colour_sample_ids':[r['sample_id'] for r in records],'formal_names_original':[r['source_name_original'] for r in records],'numeric_alias_only_no_name_or_source_identity_merge':True})
        refs=[]
        for kind,(_,_,rows) in previous.items():
            for row in rows:
                if tuple(prior_value(kind,row)[1])==rgb:refs.append({'scope':kind,'manifest':p['prior_colour_scopes'][kind]['manifest'],'sample_id':row['sample_id'],'source_row':row['source_row']})
        links.append({'exact_srgb8_sha256':rh,'exact_prior_source_refs':refs,'relation_kind':'identical_opaque_sRGB8_numeric_value_only','independent_designs_or_human_preferences_inferred':False})
    assert g['rgb-aliases.jsonl']==aliases and g['prior-rgb-links.jsonl']==links
    for row in g['rgb-aliases.jsonl']:assert all(type(v)is int for v in row['rgb8']) and row['numeric_alias_only_no_name_or_source_identity_merge'] is True
    auric_values={tuple(prior_value('auric',r)[1]) for r in previous['auric'][2]};assert not set(by_rgb)-auric_values
    repo_notice=(ROOT/p['cache']/p['files']['LICENSE.md']['git_blob_sha']).read_text();full_notice=(ROOT/p['full_notice']['cache']).read_text()
    notice=('CSS Color Module Level4 opaque named-colour table metadata.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'#named-colors\nDerivative changes: literal name/hex/decimal cell selection, numeric RGB conversion, provenance and exact prior-value/scoped-label relationship indices. Original cell strings are unchanged; no swatch styles or programs execute. Standalone repository notice line-end whitespace is normalized; exact original notice is retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in repo_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+full_notice)
    assert g['LICENSE-NOTICE.txt']==notice
    licence=[{'scope':'formal_W3C_document_table','license_original':p['data_license'],'source_repo':p['repo'],'source_revision':p['revision'],'repository_original_notice_text':repo_notice,'full_official_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'relicenses_other_sources_or_native_artwork':False}]
    upstream=['Exact prior-colour source references and numeric/label comparisons added; prior source records remain unchanged. Grants remain separate and no human ranking or native image permission is inferred. Standalone notice line endings and trailing blank lines are normalized; the exact original MIT notice is retained in license-context.jsonl.\n']
    for kind,(pm,pg,_) in previous.items():
        e=p['prior_colour_scopes'][kind];mit=pg.get('SOURCE_LICENSE.txt') if kind=='colour-dictionary' else None
        item={'scope':kind,'manifest':e['manifest'],'manifest_sha256':e['manifest_sha256'],'license_original':pm['license'],'attribution_original':pm['attribution'],'prior_source_records_rewritten':False,'relicensed_by_W3C_document_grant':False}
        if mit is not None:item['full_original_MIT_notice_text']=mit
        licence.append(item);upstream.append('\n'+kind+'\nManifest: '+e['manifest']+'\nLicence: '+pm['license']+'\nAttribution: '+json.dumps(pm['attribution'],ensure_ascii=False)+'\n')
        if pm['license']=='CC-BY-4.0':upstream.append('Licence URL: https://creativecommons.org/licenses/by/4.0/\n')
        if mit is not None:upstream.append('\n'.join(line.rstrip() for line in mit.splitlines())+'\n')
    assert g['license-context.jsonl']==licence and g['UPSTREAM-ATTRIBUTIONS.txt']==''.join(upstream).rstrip('\n')+'\n'
    counts={'formal_opaque_named_colour_assertions':148,'unique_exact_formal_sRGB8_values':139,'formal_RGB_alias_groups_with_multiple_names':9,'formal_Auric_exact_name_RGB_reuse_relations':148,'prior_RGB_source_occurrences_linked':151,'ASCII_folded_name_source_comparisons':170,'same_folded_name_different_RGB_source_occurrences':20,'new_exact_RGB_values_relative_Auric':0,'new_original_aesthetic_knowledge_or_human_preference_samples':0}
    assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    for key in ('new_network_bytes','new_independent_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_implicit_HTML_cells_typed_RGB_scoped_source_reuse_and_separate_notices_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'independent_event_parser_handles_actual_omitted_cell_closing_tags':True,'all_original_cell_tokens_order_source_spans_hex_decimal_and_aliases_verified':True,'all_prior_colour_outputs_original_types_IDs_numeric_and_label_scope_links_verified':True,'W3C_and_prior_source_grants_attributions_and_full_notices_kept_separate':True,'new_RGB_colours_or_human_preferences_claimed':False,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in ['validate_w3c_css_color_structured.py','validate_w3c_css_color_increment.py','validate_w3c_css_color_original.py']}}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args();v=validate(args.output)
    if args.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve accepted audit report bytes'
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
