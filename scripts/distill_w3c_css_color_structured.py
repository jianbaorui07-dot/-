#!/usr/bin/env python3
"""Offline source passages with ordered paragraphs and complete definition lists."""
import argparse
import copy
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_color_increment as earlier

ROOT=Path(__file__).resolve().parents[1]
INITIAL_PLAN_SHA='fe607c2894f3202f9f55cdc26cf2255d790ad4555274af8461339103030b5615'
BASE_PLAN='intake/discovery/20261102-w3c-css-color4-original-002-plan.json'
SCRIPTS=['distill_w3c_css_color_structured.py','distill_w3c_css_color_increment.py','distill_w3c_css_color_original.py']


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def code(value):return earlier.original.encode(value)
def identity(value):return sha(code(value).encode())[:24]
def clean(text):return ' '.join(text.split())


class Structure(HTMLParser):
    """No DOM execution: recognize only the qualified paragraph/list structure."""
    def __init__(self,raw):
        super().__init__(convert_charrefs=True);self.raw=raw;self.starts=[0]+[m.end() for m in re.finditer('\n',raw)]
        self.stack=[];self.outside=[];self.current=[];self.nodes=[];self.current_list=None;self.term=None;self.term_span=None;self.open_span=None;self.definition_spans=[]

    def source_offset(self):
        line,col=self.getpos();return self.starts[line-1]+col

    def flush(self):
        for part in re.split(r'\n\s*\n',''.join(self.outside)):
            if clean(part):self.nodes.append({'type':'paragraph','text':clean(part),'original_block_tag':None})
        self.outside=[]

    def handle_starttag(self,tag,attrs):
        if tag not in {'p','dl','dt','dd','a','abbr','dfn','em','strong','code','span','b','i'}:raise ValueError('Unreviewed structured source element')
        for name,value in attrs:
            if name.startswith('on') or name in {'src','style'} or (name=='href' and re.match(r'\s*(javascript|data):',value or '',re.I)):
                raise ValueError('Active source attribute is inert data, not permitted in this rendering scope')
        if tag in {'p','dl'}:
            if self.stack:raise ValueError('Nested structural source block requires separate qualification')
            self.flush()
            if tag=='p':self.current=[]
            else:self.current_list={'type':'definition_list','items':[]}
        elif tag in {'dt','dd'}:
            if self.stack!=['dl'] or (tag=='dt' and self.term is not None) or (tag=='dd' and self.term is None):raise ValueError('Term/definition source order differs')
            self.current=[];self.open_span=self.source_offset()+len(self.get_starttag_text())
        self.stack.append(tag)

    def handle_endtag(self,tag):
        if not self.stack or self.stack.pop()!=tag:raise ValueError('Unbalanced structured source markup')
        if tag=='p':
            self.nodes.append({'type':'paragraph','text':clean(''.join(self.current)),'original_block_tag':'p'});self.current=[]
        elif tag=='dt':
            self.term=clean(''.join(self.current));self.term_span=(self.open_span,self.source_offset());self.current=[]
            if not self.term:raise ValueError('Empty source term')
        elif tag=='dd':
            definition=clean(''.join(self.current))
            if not definition:raise ValueError('Empty source definition')
            self.current_list['items'].append({'term':self.term,'definition':definition})
            self.definition_spans.append((self.term_span,(self.open_span,self.source_offset())))
            self.term=None;self.current=[]
        elif tag=='dl':
            if self.term is not None or not self.current_list['items']:raise ValueError('Incomplete source definition list')
            self.nodes.append(self.current_list);self.current_list=None

    def handle_data(self,data):
        if any(tag in {'p','dt','dd'} for tag in self.stack):self.current.append(data)
        elif 'dl' in self.stack:
            if data.strip():raise ValueError('Unexpected unbound definition-list text')
        else:self.outside.append(data)

    def handle_comment(self,data):raise ValueError('Comment-bearing passages need separate qualification')
    def handle_startendtag(self,tag,attrs):raise ValueError('Void source elements are outside scope')
    def handle_decl(self,decl):raise ValueError('Source declarations are outside scope')

    def finish(self):
        self.feed(re.sub(r'<<([^<>]+)>>',lambda m:'&lt;&lt;'+m[1]+'&gt;&gt;',self.raw));self.close()
        if self.stack or self.term is not None:raise ValueError('Unclosed source structure')
        self.flush();return self.nodes,self.definition_spans


def source_span(text,a,b):
    return {'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'exact_source_sha256':sha(text[a:b].encode())}


def inputs(plan_path):
    p=read(plan_path);n=p['structured_version']
    if type(n)is not int or not 1<=n<=8:raise ValueError('Bounded structured source version required')
    if n==1 and sha(plan_path.read_bytes())!=INITIAL_PLAN_SHA:raise ValueError('Exact accepted structured passage plan required')
    bp,docs,text,prior,versions,prefix,paragraphs=earlier.inputs(ROOT/BASE_PLAN)
    for key in ('repo','revision','document_path','data_license','cache','files','legal_grant_source','full_notice','maximum_source_document_bytes','maximum_new_download_bytes','minimum_free_bytes','pending_archive_limit_bytes','maximum_new_payload_bytes','document_title_original','document_status_original','document_editor_lines_original'):
        if type(p[key])!=type(bp[key]) or p[key]!=bp[key]:raise ValueError('Fixed original source/grant/cloud boundary differs')
    accepted=[f'catalog/distilled/w3c-css-color4/original-{v:03}/manifest.json' for v in (1,2)]
    if p['accepted_CSS_original_manifests']!=accepted or set(p['accepted_CSS_original_manifest_sha256'])!=set(accepted):raise ValueError('Accepted complete original paragraph prefix differs')
    if p['execution_anchor_manifest']!=accepted[-1] or p['execution_anchor_manifest_sha256']!=p['accepted_CSS_original_manifest_sha256'][accepted[-1]]:raise ValueError('Original source anchor differs')
    for name,h in p['frozen_original_adapter_validation'].items():
        if Path(name).name!=name or sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Frozen original adapters/auditors differ')
    if (p['prior_original_knowledge_scope'],p['prior_original_knowledge_scope_sha256'])!=(earlier.original.PRIOR_SCOPE,earlier.original.PRIOR_SCOPE_SHA256):raise ValueError('Frozen original knowledge snapshot differs')
    known=set()
    for name in prior['files']:
        for line in (ROOT/name).read_text().splitlines():known.update(sha(v.encode()) for v in earlier.original.text_values(json.loads(line)))
    fps={};base_outputs=None
    structured=[f'catalog/distilled/w3c-css-color4/structured-{v:03}/manifest.json' for v in range(1,n)]
    if p.get('accepted_structured_version_manifests',[])!=structured:raise ValueError('Every earlier structured version is required once in order')
    for name in accepted+structured:
        path=ROOT/name;m,g=earlier.original.frozen(path);h=sha(path.read_bytes());fps[name]=h
        if name in accepted and h!=p['accepted_CSS_original_manifest_sha256'][name]:raise ValueError('Accepted original output SHA differs')
        if (m['source_repo'],m['source_revision'])!=(bp['repo'],bp['revision']):raise ValueError('Unrelated source prefix')
        for script,sh in m['input_fingerprint']['scripts'].items():
            if Path(script).name!=script or sha((ROOT/'scripts'/script).read_bytes())!=sh:raise ValueError('Accepted source script differs')
        if sha((ROOT/m['plan']).read_bytes())!=m['input_fingerprint']['plan_sha256']:raise ValueError('Accepted source plan differs')
        for row in g['original-knowledge.jsonl']:known.update(sha(v.encode()) for v in earlier.original.text_values(row))
        if name==accepted[0]:base_outputs=g
    scope=p['source_scope_boundaries'];start=scope['section_start_original'];end=scope['section_end_original']
    begin=text.index(start);finish=text.index(end,begin+len(start));informative=scope['all_selected_sections_informative']
    if type(informative)is not bool or not re.match(r'<h[23] id=["\'][a-z0-9-]+["\']',start):raise ValueError('Original section heading required')
    if informative and 'class="informative"' not in start:raise ValueError('Explicit informative source heading required')
    units=p['selected_complete_original_passages'];limit=p['maximum_selected_original_passages']
    if type(limit)is not int or not 1<=len(units)==limit<=16 or p['maximum_source_passage_bytes']!=16384:raise ValueError('Bounded complete passage scope differs')
    blocks=[(m.start(),m.end(),m.group()) for m in re.finditer(r'[^\n]+(?:\n(?!\n)[^\n]+)*',text)]
    material=[];new_hashes=set();previous=-1
    for s in units:
        a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
        if type(a)is not int or type(b)is not int or not previous<a<b or not begin<a<b<finish:raise ValueError('Ordered original section passage span differs')
        previous=b
        if len(raw.encode())>p['maximum_source_passage_bytes'] or sha(raw.encode())!=s['source_raw_passage_sha256']:raise ValueError('Complete original passage bytes differ')
        if (len(text[:a].encode()),len(text[:b].encode()))!=(s['utf8_byte_start'],s['utf8_byte_end']) or (text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['source_start_line'],s['source_end_line']):raise ValueError('Original UTF8/line span differs')
        members=[{'unicode_start':x,'unicode_end':y,'source_raw_block_sha256':sha(r.encode())} for x,y,r in blocks if a<=x<y<=b]
        if not members or members[0]['unicode_start']!=a or members[-1]['unicode_end']!=b or members!=s['complete_blank_line_source_members']:raise ValueError('Every complete original blank-line source member must be preserved')
        marker=s['section_informative_marker_original']
        if informative and (marker!='This section is not normative.' or marker not in text[begin:a]) or not informative and marker is not None:raise ValueError('Original informative marker differs')
        if not clean(raw).startswith(s['minimal_start_evidence']):raise ValueError('Original passage start evidence differs')
        # Grammar tokens remain literal in paragraph-only views. Their escaped renderer length must never shift definition source spans.
        if '<<' in raw and '<dl' in raw:raise ValueError('Grammar-bearing definition source spans need separate qualification')
        nodes,spans=Structure(raw).finish();h=sha(raw.encode())
        if h in known or sha(code(nodes).encode()) in known or h in new_hashes:raise ValueError('Existing source passage needs qualified reuse, never count it new')
        new_hashes.add(h);material.append((s,raw,nodes,spans))
    return p,docs,text,base_outputs,fps,material


def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,docs,text,base,prefix,units=inputs(plan_path);n=p['structured_version']
    if output!=ROOT/f'catalog/distilled/w3c-css-color4/structured-{n:03}':raise ValueError('Exact versioned structured output path required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'fixed_original_source_plan_sha256':earlier.original.PLAN_SHA256,'accepted_source_manifests':prefix,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts need a new version')
        print(json.dumps({'state':'unchanged_after_complete_original_structures_prior_versions_notices_plan_scripts_and_output_sha_verification','counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if nxt['plan']!=str(plan_path.relative_to(ROOT)) or nxt['plan_sha256']!=fp['plan_sha256']:raise ValueError('Follow the latest accepted exact next_work plan')
    knowledge=[];occurrences=[];contexts=[];relations=[];members=[]
    for s,raw,nodes,spans in units:
        kid='w3c-color-structured-'+identity([p['repo'],p['revision'],p['document_path'],sha(raw.encode())]);oid='w3c-color-structured-occ-'+identity([kid,s])
        knowledge.append({'sample_id':kid,'source_raw_passage_original':raw,'source_raw_passage_sha256':sha(raw.encode()),'derived_structured_text':nodes,'knowledge_kind':'original_attributed_editor_draft_structured_passage','structural_text_transformation':'Inert reviewed markup decoded into ordered paragraph and definition-list nodes; whitespace collapsed only in derived text. Exact primary raw passage and all source members are unchanged.','original_prose_rewritten':False,'universal_aesthetic_rule':False,'independent_scientific_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'source_path':p['document_path'],'source_git_blob_sha':p['files'][p['document_path']]['git_blob_sha'],'source_document_sha256':p['files'][p['document_path']]['sha256'],'source_selector_original':s,'source_block_bytes_or_whitespace_rewritten':False})
        context=copy.deepcopy(base['document-contexts.jsonl'][0]);context.update(context_id='w3c-color-structured-context-'+identity([oid,s['section_id_original']]),original_knowledge_sample_id=kid,original_source_occurrence_id=oid,section_id_original=s['section_id_original'],section_informative_marker_original=s['section_informative_marker_original']);contexts.append(context)
        items=[item for node in nodes if node['type']=='definition_list' for item in node['items']]
        if len(items)!=len(spans):raise ValueError('Unbound source definition list items')
        for i,(item,(term_span,definition_span)) in enumerate(zip(items,spans)):
            ta,tb=(s['unicode_start']+v for v in term_span);da,db=(s['unicode_start']+v for v in definition_span)
            relations.append({'relation_id':'w3c-color-definition-'+identity([oid,i]),'parent_knowledge_sample_id':kid,'parent_source_occurrence_id':oid,'original_item_order_zero_based':i,
                'term_original_source':text[ta:tb],'definition_original_source':text[da:db],'derived_term_text':item['term'],'derived_definition_text':item['definition'],
                'term_source_span':source_span(text,ta,tb),'definition_source_span':source_span(text,da,db),'relation_kind':'original_document_definition_list_term_and_definition','human_preference_or_independently_validated_rule':False})
        for i,member in enumerate(s['complete_blank_line_source_members']):members.append({'parent_knowledge_sample_id':kid,'parent_source_occurrence_id':oid,'original_member_order_zero_based':i,'source_span':source_span(text,member['unicode_start'],member['unicode_end']),'new_separate_knowledge_sample':False})
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'definition-relations.jsonl':relations,'block-member-index.jsonl':members,'license-context.jsonl':base['license-context.jsonl']}
    data={name:''.join(code(row)+'\n' for row in rows).encode() for name,rows in groups.items()};data['LICENSE-NOTICE.txt']=base['LICENSE-NOTICE.txt'].encode()
    counts={'new_unique_original_structured_knowledge_samples':len(knowledge),'new_original_passage_occurrences':len(occurrences),'complete_blank_line_source_members':len(members),'original_ordered_definition_relations':len(relations),'original_raw_passage_bytes':sum(len(raw.encode()) for _,raw,_,_ in units),'new_complete_simple_paragraphs_claimed':0,'new_human_preference_votes_or_native_assets':0}
    m={'state':'complete_original_CSS_Color_structured_passages_and_ordered_definition_relations_prepared','structured_version':n,'source_repo':p['repo'],'source_revision':p['revision'],'data_license':p['data_license'],'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,
        'previous_complete_original_paragraphs_separate':32,'new_network_bytes':0,'new_independent_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed',
        'outputs':[{'path':name,'bytes':len(raw),'sha256':sha(raw)} for name,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Structured output/cloud reserve reached')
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
