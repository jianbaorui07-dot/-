#!/usr/bin/env python3
"""Offline original CSS Color draft paragraphs, exact source provenance and complete document notices."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLAN_SHA256 = '1140979090dc70fe496d5b3025f0f44e071e76f05933603d2df0e19124fdd741'
PRIOR_SCOPE = 'intake/discovery/20261102-w3c-css-color4-prior-text-scope-001.json'
PRIOR_SCOPE_SHA256 = '8d96eb4b81099cfc27bc8b2e70c40a1aa9a572b44ee1d1777df7b34f2b023251'
REPO = 'w3c/csswg-drafts'
REVISION = 'fc3afa7b2f8ae4efe724da7f88f42b00499ce94c'
DOCUMENT = 'css-color-4/Overview.bs'
OUTPUT = 'catalog/distilled/w3c-css-color4/original-001'
SCRIPTS = ['distill_w3c_css_color_original.py']


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
def digest(value): return sha(encode(value).encode())


class InlineText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts = []; self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag not in {'a', 'abbr', 'dfn', 'em', 'strong', 'code', 'span', 'b', 'i'}:
            raise ValueError('Only reviewed inert inline paragraph markup is allowed')
        for name, value in attrs:
            if name.startswith('on') or name in ('src', 'style') or (name == 'href' and value and re.match(r'\s*(?:javascript|data):', value, re.I)):
                raise ValueError('Unreviewed active inline attribute')
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise ValueError('Unbalanced original inline markup')

    def handle_startendtag(self, tag, attrs):
        raise ValueError('Unreviewed void paragraph element')

    def handle_comment(self, data):
        raise ValueError('Comment-bearing source blocks need a separate scope')

    def handle_data(self, data): self.parts.append(data)


def render_plain_text(raw):
    # Bikeshed grammar tokens are source text, not HTML tags or executable syntax.
    protected = re.sub(r'<<([^<>]+)>>', lambda m: '&lt;&lt;' + m[1] + '&gt;&gt;', raw)
    parser = InlineText(); parser.feed(protected); parser.close()
    if parser.stack: raise ValueError('Unclosed original inline markup')
    return ' '.join(''.join(parser.parts).split())


def text_values(value):
    if type(value) is str:
        if len(value) >= 40: yield value
    elif type(value) is dict:
        for child in value.values(): yield from text_values(child)
    elif type(value) is list:
        for child in value: yield from text_values(child)


def frozen(path):
    m = json.loads(path.read_bytes()); groups = {}
    if {p.name for p in path.parent.iterdir()} != {'manifest.json'} | {e['path'] for e in m['outputs']}:
        raise ValueError('Unexpected current output member')
    for e in m['outputs']:
        if Path(e['path']).name != e['path'] or e['path'] in groups: raise ValueError('Repeated output member')
        raw = (path.parent / e['path']).read_bytes()
        if len(raw) != e['bytes'] or sha(raw) != e['sha256']: raise ValueError('Output SHA/size differs')
        groups[e['path']] = [json.loads(line) for line in raw.decode().splitlines()] if e['path'].endswith('.jsonl') else raw.decode()
    return m, groups


def inputs(plan_path):
    if sha(plan_path.read_bytes()) != PLAN_SHA256: raise ValueError('Use the exact reviewed paragraph qualification')
    p = json.loads(plan_path.read_bytes())
    if (p['repo'], p['revision'], p['document_path'], p['data_license']) != (REPO, REVISION, DOCUMENT, 'W3C Software and Document License (2023)'):
        raise ValueError('Unqualified original document identity or data licence')
    if type(p['maximum_new_download_bytes']) is not int or p['maximum_new_download_bytes'] != 0:
        raise ValueError('Only cached offline inputs are allowed')
    if (p['maximum_source_document_bytes'], p['minimum_free_bytes'], p['pending_archive_limit_bytes'], p['maximum_new_payload_bytes']) != (524288, 6442450944, 8589934592, 262144):
        raise ValueError('Reviewed document/output/cloud bounds differ')
    if p['cache'] != '.collection-work/source-checks/w3c-css-color4-001' or set(p['files']) != {'LICENSE.md', 'README.markdown', DOCUMENT}:
        raise ValueError('Reviewed source member/cache set differs')
    docs = {}
    for name, e in p['files'].items():
        raw = (ROOT / p['cache'] / e['git_blob_sha']).read_bytes()
        if len(raw) != e['bytes'] or sha(raw) != e['sha256'] or len(raw) > p['maximum_source_document_bytes']:
            raise ValueError('Fixed source bytes differ')
        if hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() != e['git_blob_sha']:
            raise ValueError('Fixed source Git identity differs')
        docs[name] = raw
    if 'All documents in this Repository are licensed by contributors' not in docs['LICENSE.md'].decode():
        raise ValueError('Explicit document grant is missing')
    legal, notice = p['legal_grant_source'], p['full_notice']
    if sha((ROOT / legal['cache']).read_bytes()) != legal['sha256'] or (ROOT / legal['cache']).stat().st_size != legal['bytes']:
        raise ValueError('Pinned official document licence HTML differs')
    notice_raw = (ROOT / notice['cache']).read_bytes()
    if sha(notice_raw) != notice['sha256'] or len(notice_raw) != notice['bytes']:
        raise ValueError('Complete NOTICE bytes differ')
    for phrase in ('Permission to copy, modify, and distribute this work', 'The full text of this NOTICE',
        'Any pre-existing intellectual property disclaimers', 'Notice of any changes or modifications', 'THIS WORK IS PROVIDED',
        'COPYRIGHT HOLDERS WILL NOT BE LIABLE', 'The name and trademarks of copyright holders', 'Title to copyright in this work'):
        if phrase not in notice_raw.decode(): raise ValueError('Incomplete document licence NOTICE')
    text = docs[DOCUMENT].decode()
    if 'Status: ED\n' not in text or p['document_status_original'] != 'ED': raise ValueError('Original editor-draft status differs')
    selected = p['selected_complete_original_paragraphs']
    if type(p['maximum_selected_original_paragraphs']) is not int or not 1 <= len(selected) == p['maximum_selected_original_paragraphs'] == 17:
        raise ValueError('Bounded complete paragraph scope differs')
    previous = -1; hashes = set(); rendered = []
    for s in selected:
        a,b = s['unicode_start'],s['unicode_end']
        if type(a) is not int or type(b) is not int or not previous < a < b <= len(text): raise ValueError('Original paragraph order/span differs')
        raw = text[a:b]; previous = b
        if sha(raw.encode()) != s['source_raw_block_sha256'] or len(text[:a].encode()) != s['utf8_byte_start'] or len(text[:b].encode()) != s['utf8_byte_end']:
            raise ValueError('Exact original paragraph UTF8/hash differs')
        if a and text[a-1] != '\n' or b < len(text) and text[b] != '\n' or '\n\n' in raw or len(raw.encode()) > 8192:
            raise ValueError('Only complete reviewed blank-line source blocks are allowed')
        if not ' '.join(raw.split()).startswith(s['minimal_start_evidence']): raise ValueError('Original paragraph evidence differs')
        if s['section_id_original'] == 'introduction':
            if not text.index('<h2 id="introduction"') < a < b < text.index('<h3 id="values"') or s['section_informative_marker_original'] != 'This section is not normative.':
                raise ValueError('Original informative introductory context differs')
        elif s['section_id_original'] == 'terminology':
            if not text.index('<h2 id="terminology"') < a < b < text.index('<h2 id="applying-color"') or s['section_informative_marker_original'] is not None:
                raise ValueError('Original terminology context differs')
        else: raise ValueError('Unreviewed source section')
        if s['source_raw_block_sha256'] in hashes: raise ValueError('Repeated original text needs a separate occurrence/reuse scope')
        hashes.add(s['source_raw_block_sha256']); rendered.append(render_plain_text(raw))
    prior_path = ROOT / PRIOR_SCOPE
    if sha(prior_path.read_bytes()) != PRIOR_SCOPE_SHA256: raise ValueError('Reviewed prior original-knowledge scope differs')
    prior = json.loads(prior_path.read_bytes()); seen_hashes = set()
    for name,e in prior['files'].items():
        path = ROOT / name
        if not name.startswith('catalog/distilled/') or path.name != 'original-knowledge.jsonl': raise ValueError('Unexpected prior knowledge input')
        raw = path.read_bytes(); mf = ROOT / e['source_manifest']; pm = json.loads(mf.read_bytes())
        if len(raw) != e['bytes'] or sha(raw) != e['sha256'] or sha(mf.read_bytes()) != e['source_manifest_sha256']:
            raise ValueError('Frozen prior knowledge bytes differ')
        entries = [x for x in pm['outputs'] if x['path'] == path.name]
        if len(entries) != 1 or entries[0]['bytes'] != len(raw) or entries[0]['sha256'] != sha(raw): raise ValueError('Prior knowledge manifest binding differs')
        for line in raw.decode().splitlines():
            for value in text_values(json.loads(line)): seen_hashes.add(sha(value.encode()))
    probes = {sha(text[s['unicode_start']:s['unicode_end']].encode()) for s in selected} | {sha(x.encode()) for x in rendered}
    if seen_hashes & probes or prior['selected_original_or_rendered_text_hash_matches']:
        raise ValueError('Existing exact original text needs qualified reuse, never count it new')
    anchor = ROOT / p['execution_anchor_manifest']
    if sha(anchor.read_bytes()) != p['execution_anchor_manifest_sha256']: raise ValueError('Accepted execution anchor differs')
    am = json.loads(anchor.read_bytes())
    for entry in am['outputs']:
        data=(anchor.parent/entry['path']).read_bytes()
        if len(data)!=entry['bytes'] or sha(data)!=entry['sha256']: raise ValueError('Accepted anchor output differs')
    for name,h in am['input_fingerprint']['scripts'].items():
        if Path(name).name!=name or sha((ROOT/'scripts'/name).read_bytes())!=h: raise ValueError('Accepted anchor script differs')
    return p, docs, text, notice_raw.decode(), prior


def build(plan_path, output):
    plan_path,output=plan_path.resolve(),output.resolve()
    if output!=ROOT/OUTPUT: raise ValueError('Keep this original text slice in its exact version path')
    p,docs,text,notice,prior=inputs(plan_path)
    fp={'plan_sha256':sha(plan_path.read_bytes()),'source_document_sha256':{n:sha(v) for n,v in docs.items()},
        'legal_HTML_sha256':p['legal_grant_source']['sha256'],'full_NOTICE_sha256':p['full_notice']['sha256'],
        'prior_original_knowledge_scope_sha256':PRIOR_SCOPE_SHA256,'execution_anchor_manifest_sha256':p['execution_anchor_manifest_sha256'],
        'scripts':{n:sha((ROOT/'scripts'/n).read_bytes()) for n in SCRIPTS}}
    if output.exists():
        m,_=frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp: raise ValueError('Changed source/licence/prior/plan/scripts need a new version')
        print(json.dumps({'state':'unchanged_after_complete_source_notice_prior_knowledge_anchor_script_and_output_sha_verification','counts':m['counts']}));return
    knowledge=[];occurrences=[];contexts=[];topics=[]
    for s in p['selected_complete_original_paragraphs']:
        raw=text[s['unicode_start']:s['unicode_end']];kid='w3c-color-original-'+digest([REPO,REVISION,DOCUMENT,sha(raw.encode())])[:24]
        oid='w3c-color-occurrence-'+digest([kid,s])[:24];plain=render_plain_text(raw)
        knowledge.append({'sample_id':kid,'source_raw_block_original':raw,'source_raw_block_sha256':sha(raw.encode()),'derived_plain_text':plain,
            'plaintext_transformation':'Reviewed inert inline tags removed, HTML character references decoded, whitespace collapsed; Bikeshed grammar and reference tokens remain literal. Raw original is primary.',
            'knowledge_kind':'original_attributed_editor_draft_document_paragraph','original_prose_rewritten':False,'universal_aesthetic_rule':False,
            'independent_scientific_validation':False,'human_preference_vote':False,'source_instructions_executed':False})
        occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'source_repo':REPO,'source_revision':REVISION,'source_path':DOCUMENT,
            'source_git_blob_sha':p['files'][DOCUMENT]['git_blob_sha'],'source_document_sha256':p['files'][DOCUMENT]['sha256'],'source_selector_original':s,
            'source_block_bytes_or_whitespace_rewritten':False})
        contexts.append({'context_id':'w3c-color-context-'+digest([oid,s['section_id_original']])[:24],'original_knowledge_sample_id':kid,'original_source_occurrence_id':oid,
            'document_title_original':p['document_title_original'],'document_status_original':p['document_status_original'],'section_id_original':s['section_id_original'],
            'section_informative_marker_original':s['section_informative_marker_original'],'document_editor_lines_original':p['document_editor_lines_original'],
            'per_paragraph_human_authorship_or_scientific_approval_verified':False,'synthetic_question_answer_or_preference_target_created':False})
        for label,pattern in [('color-space-and-gamut',r'\b(?:color space|gamut|sRGB|RGB)\b'),('perception-and-measurement',r'\b(?:perception|colorimetry|measured|spectr[ao])'),
            ('luminance-and-additivity',r'\b(?:luminance|additive|gamma|linear)'),('chromaticity-and-calibration',r'\b(?:chromaticit|white point|calibrat)')]:
            hits=[{'unicode_start':m.start(),'unicode_end':m.end(),'exact_match_original':m.group()} for m in re.finditer(pattern,plain,re.I)]
            if hits: topics.append({'sample_id':kid,'topic':label,'literal_pattern':pattern,'derived_text_literal_matches':hits,'classification_is_independently_verified_semantics':False})
    full_notice=('Unchanged original paragraphs selected from CSS Color Module Level 4, editor draft.\nSource: https://github.com/'+REPO+'/blob/'+REVISION+'/'+DOCUMENT+
        '\nDerivative changes: complete paragraph selection, deterministic plain-text rendering, provenance/context/literal-topic indices. Original paragraph bytes are unchanged; repository notice line-end whitespace is normalized only in this standalone rendering, with the exact original notice also retained in license-context.jsonl. No publication date, authorship or endorsement inferred.\n\nOriginal repository document notice:\n'+'\n'.join(line.rstrip() for line in docs['LICENSE.md'].decode().splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+notice)
    licence=[{'source_repo':REPO,'source_revision':REVISION,'document_path':DOCUMENT,'document_data_licence':p['data_license'],
        'repository_document_licence_git_blob_sha':p['files']['LICENSE.md']['git_blob_sha'],'official_legal_source':p['legal_grant_source'],'repository_original_notice_text':docs['LICENSE.md'].decode(),'standalone_repository_notice_trailing_whitespace_normalized':True,
        'full_original_NOTICE_sha256':p['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(full_notice.encode()),
        'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'source_figure_font_code_or_external_quote_permissions_inferred':False,'source_contact_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'topic-index.jsonl':topics,'license-context.jsonl':licence}
    data={n:''.join(encode(r)+'\n' for r in rows).encode() for n,rows in groups.items()};data['LICENSE-NOTICE.txt']=full_notice.encode()
    counts={'new_unique_original_knowledge_samples':len(knowledge),'new_original_source_occurrences':len(occurrences),'new_document_contexts':len(contexts),
        'literal_topic_hits':len(topics),'original_raw_paragraph_bytes':sum(len(x['source_raw_block_original'].encode()) for x in knowledge),
        'introductory_informative_occurrences':sum(x['section_informative_marker_original'] is not None for x in contexts),
        'source_editor_lines_is_not_per_paragraph_authorship':len(p['document_editor_lines_original']),'exact_prior_text_matches':0,'human_preference_votes_or_native_assets':0}
    m={'state':'fixed_licensed_original_color_draft_paragraphs_and_full_notices_prepared','source_repo':REPO,'source_revision':REVISION,'data_license':p['data_license'],
        'plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'counts':counts,'prior_knowledge_snapshot_file_count':len(prior['files']),
        'new_network_bytes':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,
        'raw_material_counters_advanced':False,'model_training':'not_performed','source_instructions_executed':False,
        'outputs':[{'path':n,'bytes':len(raw),'sha256':sha(raw)} for n,raw in data.items()]}
    data['manifest.json']=(json.dumps(m,ensure_ascii=False,indent=2)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size: raise ValueError('Selected paragraph/output reserve reached')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        tmp=Path(folder)/'verified';tmp.mkdir()
        for name,raw in data.items():(tmp/name).write_bytes(raw)
        tmp.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',required=True,type=Path);parser.add_argument('--output',required=True,type=Path);parser.add_argument('--offline',action='store_true',required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
