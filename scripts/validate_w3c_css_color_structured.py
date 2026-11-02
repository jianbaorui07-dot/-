#!/usr/bin/env python3
"""Independent XML-tree/raw-span audit of the qualified inert structured passages."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import validate_w3c_css_color_increment as earlier

ROOT=Path(__file__).resolve().parents[1]
INITIAL_PLAN_SHA='fe607c2894f3202f9f55cdc26cf2255d790ad4555274af8461339103030b5615'
MEMBERS={'original-knowledge.jsonl','source-occurrences.jsonl','document-contexts.jsonl','definition-relations.jsonl','block-member-index.jsonl','license-context.jsonl','LICENSE-NOTICE.txt'}


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes(),object_pairs_hook=earlier.first.unique)
def clean(text):return ' '.join(text.split())
def ident(value):return earlier.first.ident(value)


def tree_view(raw):
    assert '<!' not in raw and '<?' not in raw and not ('<<' in raw and '<dl' in raw)
    protected=re.sub(r'<<([^<>]+)>>',lambda m:'&lt;&lt;'+m[1]+'&gt;&gt;',raw)
    root=ET.fromstring('<source>'+protected+'</source>')
    allowed={'source','p','dl','dt','dd','a','abbr','dfn','em','strong','code','span','b','i'}
    for element in root.iter():
        assert element.tag in allowed
        for name,value in element.attrib.items():
            assert not name.startswith('on') and name not in {'src','style'}
            assert name!='href' or not re.match(r'\s*(?:javascript|data):',value,re.I)
    nodes=[]
    def outside(value):
        for block in re.split(r'\n\s*\n',value or ''):
            if clean(block):nodes.append({'type':'paragraph','text':clean(block),'original_block_tag':None})
    pending=root.text or ''
    pairs=[]
    for child in root:
        if child.tag in {'a','abbr','dfn','em','strong','code','span','b','i'}:
            assert all(e.tag not in {'p','dl','dt','dd'} for e in child.iter())
            pending+=''.join(child.itertext())+(child.tail or '')
            continue
        outside(pending);pending=''
        if child.tag=='p':
            assert all(x.tag not in {'p','dl','dt','dd'} for x in list(child))
            nodes.append({'type':'paragraph','text':clean(''.join(child.itertext())),'original_block_tag':'p'})
        else:
            assert child.tag=='dl' and not (child.text or '').strip()
            children=list(child);assert len(children)>0 and len(children)%2==0
            items=[]
            for i in range(0,len(children),2):
                term,definition=children[i:i+2];assert term.tag=='dt' and definition.tag=='dd'
                assert not (term.tail or '').strip() and not (definition.tail or '').strip()
                items.append({'term':clean(''.join(term.itertext())),'definition':clean(''.join(definition.itertext()))})
                assert items[-1]['term'] and items[-1]['definition']
            nodes.append({'type':'definition_list','items':items});pairs.extend(items)
        pending+=child.tail or ''
    outside(pending)
    matches=list(re.finditer(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>',raw,re.S))
    assert len(matches)==len(pairs)
    for match,item in zip(matches,pairs):assert clean(match[1])==item['term'] and clean(match[2])==item['definition']
    return nodes,matches


def span(text,a,b):
    return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'exact_source_sha256':sha(text[a:b].encode())}


def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified
    if str(mf) in verified:return verified[str(mf)]
    m=read(mf);fp=m['input_fingerprint'];n=m['structured_version'];assert type(n)is int and 1<=n<=8
    assert m['state']=='complete_original_CSS_Color_structured_passages_and_ordered_definition_relations_prepared'
    assert {x.name for x in output.iterdir()}==MEMBERS|{'manifest.json'}
    assert len(m['outputs'])==len(MEMBERS) and {e['path'] for e in m['outputs']}==MEMBERS
    groups={}
    for e in m['outputs']:
        assert Path(e['path']).name==e['path'];path=output/e['path'];raw=path.read_bytes()
        assert len(raw)==e['bytes'] and sha(raw)==e['sha256']
        groups[e['path']]=earlier.first.checked_jsonl(path,e) if path.suffix=='.jsonl' else raw.decode()
    plan_path=ROOT/m['plan'];assert sha(plan_path.read_bytes())==fp['plan_sha256'];p=read(plan_path)
    assert p['structured_version']==n
    if n==1:assert fp['plan_sha256']==INITIAL_PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['data_license'])==(earlier.first.REPO,earlier.first.REV,'W3C Software and Document License (2023)')
    assert set(fp)=={'plan_sha256','fixed_original_source_plan_sha256','accepted_source_manifests','scripts'}
    assert fp['fixed_original_source_plan_sha256']==earlier.first.PLAN_SHA
    assert set(fp['scripts'])=={'distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py'}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    for name,h in p['frozen_original_adapter_validation'].items():assert sha((ROOT/'scripts'/name).read_bytes())==h
    original=[f'catalog/distilled/w3c-css-color4/original-{v:03}/manifest.json' for v in (1,2)]
    previous_structured=[f'catalog/distilled/w3c-css-color4/structured-{v:03}/manifest.json' for v in range(1,n)]
    assert p['accepted_CSS_original_manifests']==original and set(p['accepted_CSS_original_manifest_sha256'])==set(original)
    assert p.get('accepted_structured_version_manifests',[])==previous_structured
    assert set(fp['accepted_source_manifests'])==set(original+previous_structured)
    # This helper audits source blobs, full document grant, prior84 files and both original versions independently.
    if 'accepted_originals' not in verified:verified['accepted_originals']=earlier.validate((ROOT/original[-1]).parent)
    base,bg=earlier.members(ROOT/original[0]);bp=read(ROOT/base['plan'])
    for key in ('repo','revision','document_path','data_license','cache','files','legal_grant_source','full_notice','maximum_source_document_bytes','maximum_new_download_bytes','minimum_free_bytes','pending_archive_limit_bytes','maximum_new_payload_bytes','document_title_original','document_status_original','document_editor_lines_original'):
        assert type(p[key])==type(bp[key]) and p[key]==bp[key]
    known=set();prior=read(ROOT/p['prior_original_knowledge_scope'])
    assert sha((ROOT/p['prior_original_knowledge_scope']).read_bytes())==p['prior_original_knowledge_scope_sha256']==earlier.first.PRIOR_SHA
    for name,e in prior['files'].items():
        for row in earlier.first.checked_jsonl(ROOT/name,e):known.update(sha(s.encode()) for s in earlier.first.strings(row))
    for name in original+previous_structured:
        path=ROOT/name;assert sha(path.read_bytes())==fp['accepted_source_manifests'][name]
        if name in original:assert sha(path.read_bytes())==p['accepted_CSS_original_manifest_sha256'][name];pm,pg=earlier.members(path)
        else:
            validate(path.parent,verified);pm=read(path);pg={e['path']:earlier.first.checked_jsonl(path.parent/e['path'],e) for e in pm['outputs'] if e['path'].endswith('.jsonl')}
        for row in pg['original-knowledge.jsonl']:known.update(sha(s.encode()) for s in earlier.first.strings(row))
    assert p['execution_anchor_manifest']==original[-1] and sha((ROOT/original[-1]).read_bytes())==p['execution_anchor_manifest_sha256']
    previous_iteration=('catalog/iteration-20261102-w3c-css-color4-original-002.json' if n==1 else
        'catalog/iteration-'+Path(read(ROOT/previous_structured[-1])['plan']).name[:8]+f'-w3c-css-color4-structured-{n-1:03}.json')
    parent=read(ROOT/previous_iteration);assert parent['next_work']['plan']==m['plan'] and parent['next_work']['plan_sha256']==fp['plan_sha256']
    text=(ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_text();scope=p['source_scope_boundaries']
    start=scope['section_start_original'];end=scope['section_end_original'];begin=text.index(start);finish=text.index(end,begin+len(start))
    assert re.match(r'<h[23] id=["\'][a-z0-9-]+["\']',start)
    informative=scope['all_selected_sections_informative'];assert type(informative)is bool
    if informative:assert 'class="informative"' in start
    ss=p['selected_complete_original_passages'];assert type(p['maximum_selected_original_passages'])is int and 1<=len(ss)==p['maximum_selected_original_passages']<=16
    assert p['maximum_source_passage_bytes']==16384
    blocks=[];offset=0
    for part in re.split(r'(\n{2,})',text):
        if part and not part.startswith('\n\n'):blocks.append((offset,offset+len(part),part))
        offset+=len(part)
    expected_k=[];expected_o=[];expected_c=[];expected_r=[];expected_b=[];previous=-1;new_hashes=set();raw_bytes=0
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and previous<a<b and begin<a<b<finish;previous=b
        assert s['section_id_original'] in start
        raw=text[a:b];h=sha(raw.encode());nodes,matches=tree_view(raw);assert len(raw.encode())<=16384
        assert h==s['source_raw_passage_sha256'] and h not in known and h not in new_hashes
        assert sha(earlier.first.canonical(nodes).encode()) not in known
        new_hashes.add(h);raw_bytes+=len(raw.encode())
        assert (len(text[:a].encode()),len(text[:b].encode()))==(s['utf8_byte_start'],s['utf8_byte_end'])
        assert (text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['source_start_line'],s['source_end_line'])
        assert clean(raw).startswith(s['minimal_start_evidence'])
        members=[{'unicode_start':x,'unicode_end':y,'source_raw_block_sha256':sha(r.encode())} for x,y,r in blocks if a<=x<y<=b]
        assert members==s['complete_blank_line_source_members'] and members[0]['unicode_start']==a and members[-1]['unicode_end']==b
        marker=s['section_informative_marker_original']
        if informative:assert marker=='This section is not normative.' and marker in text[begin:a]
        else:assert marker is None
        kid='w3c-color-structured-'+ident([p['repo'],p['revision'],p['document_path'],h]);oid='w3c-color-structured-occ-'+ident([kid,s])
        expected_k.append({'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':h,'derived_structured_text':nodes,'knowledge_kind':'original_attributed_editor_draft_structured_passage','structural_text_transformation':'Inert reviewed markup decoded into ordered paragraph and definition-list nodes; whitespace collapsed only in derived text. Exact primary raw passage and all source members are unchanged.','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        expected_o.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['files'][p['document_path']]['git_blob_sha'],'source_document_sha256':p['files'][p['document_path']]['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        context=copy.deepcopy(bg['document-contexts.jsonl'][0]);context.update(context_id='w3c-color-structured-context-'+ident([oid,s['section_id_original']]),original_knowledge_sample_id=kid,original_source_occurrence_id=oid,section_id_original=s['section_id_original'],section_informative_marker_original=marker);expected_c.append(context)
        items=[item for node in nodes if node['type']=='definition_list' for item in node['items']]
        for i,(match,item) in enumerate(zip(matches,items)):
            ta,tb=a+match.start(1),a+match.end(1);da,db=a+match.start(2),a+match.end(2)
            expected_r.append({'relation_id':'w3c-color-definition-'+ident([oid,i]),'parent_knowledge_sample_id':kid,'parent_source_occurrence_id':oid,'original_item_order_zero_based':i,'term_original_source':text[ta:tb],'definition_original_source':text[da:db],'derived_term_text':item['term'],'derived_definition_text':item['definition'],'term_source_span':span(text,ta,tb),'definition_source_span':span(text,da,db),'relation_kind':'original_document_definition_list_term_and_definition','human_preference_or_independently_validated_rule':False})
        for i,member in enumerate(members):expected_b.append({'parent_knowledge_sample_id':kid,'parent_source_occurrence_id':oid,'original_member_order_zero_based':i,'source_span':span(text,member['unicode_start'],member['unicode_end']),'new_separate_knowledge_sample':False})
    assert groups['original-knowledge.jsonl']==expected_k and groups['source-occurrences.jsonl']==expected_o and groups['document-contexts.jsonl']==expected_c
    assert groups['definition-relations.jsonl']==expected_r and groups['block-member-index.jsonl']==expected_b
    assert groups['LICENSE-NOTICE.txt']==bg['LICENSE-NOTICE.txt'] and groups['license-context.jsonl']==bg['license-context.jsonl']
    counts={'new_unique_original_structured_knowledge_samples':len(ss),'new_original_passage_occurrences':len(ss),'complete_blank_line_source_members':len(expected_b),'original_ordered_definition_relations':len(expected_r),'original_raw_passage_bytes':raw_bytes,'new_complete_simple_paragraphs_claimed':0,'new_human_preference_votes_or_native_assets':0}
    assert m['counts']==counts and all(type(v)is int for v in m['counts'].values())
    assert m['previous_complete_original_paragraphs_separate']==32
    for key in ('new_network_bytes','new_independent_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[key])is int and m[key]==0
    assert m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']=='not_performed'
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    report={'state':'independent_original_structured_CSS_passages_complete_context_definition_order_and_notices_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,
        'independent_XML_tree_and_raw_definition_span_algorithms':True,'all_source_members_context_caveats_term_definition_order_UTF8_and_lines_verified':True,'accepted_original_versions_full_source_prior_knowledge_and_notices_verified':2,'accepted_prior_structured_versions_verified':n-1,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in ['validate_w3c_css_color_original.py','validate_w3c_css_color_increment.py']}}
    verified[str(mf)]=report;return report


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True,type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args();v=validate(args.output)
    if args.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve accepted audit report bytes'
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
