#!/usr/bin/env python3
"""Additional source-scope audit for active prose versus comments/held context."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())


def validate(plan_path):
    p=read(plan_path);descriptor=p['source_scope_qualification_validator']
    assert descriptor['path']=='scripts/validate_w3c_css_grid_item_scope.py'
    assert sha(Path(__file__).read_bytes())==descriptor['sha256']
    qpath=ROOT/p['source_scope_qualification']['path'];assert sha(qpath.read_bytes())==p['source_scope_qualification']['sha256'];q=read(qpath)
    assert (q['repo'],q['revision'],q['document_path'])==(p['repo'],p['revision'],p['document_path'])
    assert p['document_path']=='css-grid-1/Overview.bs' and p['revision']=='fc3afa7b2f8ae4efe724da7f88f42b00499ce94c'
    raw=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes()
    assert len(raw)==p['source_document']['bytes'] and sha(raw)==p['source_document']['sha256']==q['source_document_sha256']
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==p['source_document']['git_blob_sha'];text=raw.decode()
    # Scan delimiters independently from the qualification writer's regex.
    comments=[];cursor=0
    while True:
        start=text.find('<!--',cursor)
        if start<0:break
        close=text.find('-->',start+4);assert close>=0,'Unclosed source comment requires a new scope'
        comments.append((start,close+3));cursor=close+3
    assert len(comments)==q['source_HTML_comment_intervals_checked']
    assert q['all_selected_original_source_ranges_outside_HTML_comments'] is True
    proposals=[]
    for a,b in comments:
        if 'position: grid' in text[a:b]:proposals.append({'unicode_start':a,'unicode_end':b,'raw_comment_sha256':sha(text[a:b].encode())})
    assert proposals==q['excluded_commented_proposal_ranges'] and len(proposals)==1
    held=[]
    for s in q['held_source_blocks_not_materialized']:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and 0<=a<b<=len(text)
        assert sha(text[a:b].encode())==s['source_raw_block_sha256'] and text.count('\n',0,a)+1==s['source_start_line']
        assert type(s['in_original_source_HTML_comment'])is bool
        assert s['in_original_source_HTML_comment']==any(ca<=a<b<=cb for ca,cb in comments)
        held.append((a,b))
    selected=p['selected_complete_original_paragraphs'];assert 1<=len(selected)==q['selected_complete_source_paragraphs']<=16
    for s in selected:
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and 0<=a<b<=len(text)
        assert s['selected_raw_block_outside_source_HTML_comments'] is True
        assert sha(text[a:b].encode())==s['source_raw_block_sha256']
        assert not any(ca<b and a<cb for ca,cb in comments),'Commented-out proposals are not active document guidance'
        assert not any(ha<b and a<hb for ha,hb in held),'Preserve complete held list/table/caveat context before promotion'
    return {'state':'independent_Grid_item_source_scope_comment_and_held_context_boundaries_verified',
        'plan':str(plan_path.relative_to(ROOT)) if plan_path.is_relative_to(ROOT) else str(plan_path),
        'plan_sha256':sha(plan_path.read_bytes()),'source_document_sha256':sha(raw),
        'qualification':p['source_scope_qualification']['path'],'qualification_sha256':sha(qpath.read_bytes()),
        'complete_selected_source_paragraphs_checked':len(selected),'source_HTML_comment_ranges_checked':len(comments),
        'commented_proposals_excluded':len(proposals),'complete_held_source_blocks_preserved':len(held),
        'source_network_calls':0,'source_instructions_executed':False,'validator_sha256':sha(Path(__file__).read_bytes())}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',required=True,type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args();v=validate(args.plan.resolve())
    if args.report:
        raw=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw,'Preserve existing source-scope audit report'
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
    print(json.dumps(v,ensure_ascii=False))
