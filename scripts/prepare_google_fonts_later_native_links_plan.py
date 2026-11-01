"""Prepare a bounded, separate native-paragraph-reference scope from verified cached glossary prose."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import shutil

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_glossary_axis_controls import frozen_native_history
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import sha
from google_fonts_glossary_ancestry import verified_glossary_parents
from google_fonts_glossary_native_links import paragraph_links, PATTERN
from google_fonts_knowledge_source import source_ref
from validate_google_fonts_glossary_native_links import source_links

ROOT=Path(__file__).resolve().parents[1]
REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def read(path): return json.loads(path.read_bytes())


def prepare(corpus, output, prior):
    corpus=corpus.resolve();output=output.resolve();parent_path=str(corpus.relative_to(ROOT));parent_hash=sha(corpus.read_bytes());last,_=checked_manifest(corpus,parent_hash);last_plan=read(ROOT/last['plan']);root_path=ROOT/last_plan['source_scope_qualification'];last_q=read(root_path)
    paths={**last['input_fingerprint']['prior_original_glossary_manifests'],parent_path:parent_hash}
    assert len(paths)==31 and parent_path.endswith('glossary-original-031/manifest.json')
    guides=knowledge_chain(ROOT/last_plan['parent_original_guide_knowledge_manifest'],last_plan['parent_original_guide_knowledge_manifest_sha256']);guide_hashes={path:sha((ROOT/path).read_bytes()) for path,_,_ in guides}
    q={'prepared_parent_glossary_manifest':parent_path,'prepared_parent_glossary_manifest_sha256':parent_hash,'prior_original_glossary_manifests':paths}
    known={};old,_=verified_glossary_parents({'prior_original_glossary_manifests':paths},q,guide_hashes,known)
    assert (old['terms'],old['samples'],old['occurrences'])==(185,505,534)
    inventory_path=ROOT/last_plan['candidate_inventory'];assert sha(inventory_path.read_bytes())==last_plan['candidate_inventory_sha256'];inventory=read(inventory_path);assert inventory['revision']==REV and inventory['observed_term_directory_candidates']==185
    terms={};registry={};groups={};plans={};excluded=set();ordered=[]
    for path,value in paths.items():
        m,g=checked_manifest(ROOT/path,value);groups[path]=g;plans[path]=read(ROOT/m['plan'])
        for name in ('source-glossary-terms.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl'):
            for row in g[name]:registry[(str(Path(path).parent/name),row['sample_id'])]=(row,source_ref(path,name,row))
        for row in g['source-glossary-terms.jsonl']:
            native=row['term_id_original'];assert native not in terms;terms[native]=source_ref(path,'source-glossary-terms.jsonl',row);ordered.append((path,native))
            if int(Path(path).parent.name.rsplit('-',1)[1])<=5:excluded.add(native)
    for path,_,g in guides:
        for row in g.get('original-knowledge.jsonl',[]):registry[(str(Path(path).parent/'original-knowledge.jsonl'),row['sample_id'])]=(row,source_ref(path,'original-knowledge.jsonl',row))
    assert set(terms)=={r['term_id_original'] for r in inventory['candidate_rows']} and len(excluded)==20
    prior_map={};already=set()
    for i,path in enumerate(prior,1):
        relative=str(path.resolve().relative_to(ROOT));assert relative==f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json';value=sha((ROOT/relative).read_bytes());m,_=checked_manifest(ROOT/relative,value)
        assert m['input_fingerprint']['prior_later_source_relation_manifests']==prior_map and m['input_fingerprint']['frozen_original_glossary_manifests']==paths
        ids=m['source_native_term_ids_original'];assert not set(ids)&(already|excluded);already.update(ids);prior_map[relative]=value
    selected=[(path,native) for path,native in ordered if native not in already|excluded][:8];assert selected
    selected_ids=[native for _,native in selected];receipts={};bodies={};source_manifests={}
    for path,native in selected:
        row,rr=registry[(terms[native]['path'],terms[native]['record_id'])];assert rr==terms[native];source=row['source_body_path'];receipt=plans[path]['sources'][source];raw=(ROOT/plans[path]['cache']/receipt['git_blob_sha']).read_bytes();checked_source(raw,receipt);assert sha(raw)==row['source_body_sha256'];receipts[source]={**receipt,'cache':plans[path]['cache']};bodies[source]=raw.decode();source_manifests[path]=paths[path]
    links=[];pairs=set();unmatched=set();paragraphs=0
    for path,native in selected:
        for occurrence in groups[path]['knowledge-occurrences.jsonl']:
            if occurrence['source_glossary_term_ref']!=terms[native]:continue
            r=occurrence['original_knowledge_ref'];sample,rr=registry[(r['path'],r['record_id'])];assert rr==r;body=bodies[occurrence['source_path']];original=sample['decoded_source_text_original'];parsed=paragraph_links(original,body,occurrence['source_span']);assert parsed==source_links(original,body,occurrence['source_span']);paragraphs+=1
            for link in parsed:
                target=link['source_link_native_term_id_original'];links.append((native,target))
                if target in terms:pairs.add((native,target))
                else:unmatched.add(target)
    assert links and len(receipts)==len(selected)<=8
    for key in ('frozen_native_link_association_manifest','frozen_native_link_association_manifest_sha256','frozen_native_target_resolution_manifests'):q[key]=last_plan[key]
    frozen_native_history(q,q)
    grant_path=last_q['existing_original_content_qualification'];assert sha((ROOT/grant_path).read_bytes())==last_q['existing_original_content_qualification_sha256'];grant=read(ROOT/grant_path)
    for path,receipt in grant['verified_files'].items():
        if path in ('cc-by-sa/README.md','cc-by-sa/LICENSE.txt','cc-by-sa/knowledge/README.md','cc-by-sa/knowledge/contributors.textproto'):checked_source((ROOT/grant['cache']/receipt['git_blob_sha']).read_bytes(),receipt)
    assert shutil.disk_usage(ROOT).free>6442450944
    result={'state':'bounded_existing_original_paragraph_reference_plan_requires_current_PR_main_readback_then_separate_adapter_and_independent_audit','source_repo':'google/fonts','source_revision':REV,'data_license':'CC-BY-SA-4.0','prepared_corpus_review_scope':'original031_current_review_prepared_corpus_must_be_main_readback_verified_before_execution','prepared_parent_original_glossary_manifest':parent_path,'prepared_parent_original_glossary_manifest_sha256':parent_hash,'frozen_original_glossary_manifests':paths,'frozen_original_guide_knowledge_manifests':guide_hashes,'candidate_inventory':str(inventory_path.relative_to(ROOT)),'candidate_inventory_sha256':sha(inventory_path.read_bytes()),'existing_original_content_qualification':grant_path,'existing_original_content_qualification_sha256':sha((ROOT/grant_path).read_bytes()),'explicit_grant_sha256':grant['explicit_grant_sha256'],'license_legal_text_sha256':grant['license_legal_text_sha256'],'frozen_native_link_association_manifest':q['frozen_native_link_association_manifest'],'frozen_native_link_association_manifest_sha256':q['frozen_native_link_association_manifest_sha256'],'frozen_native_target_resolution_manifests':q['frozen_native_target_resolution_manifests'],'excluded_original_base_source_term_ids':sorted(excluded),'prior_later_source_relation_manifests':prior_map,'selected_source_original_glossary_manifests':source_manifests,'selected_source_native_term_ids_in_original_order':selected_ids,'source_small_text_receipts':receipts,'source_small_text_members_reused_without_download':len(receipts),'source_small_text_bytes_reused_without_download':sum(r['bytes'] for r in receipts.values()),'exact_original_native_link_shape':PATTERN,'preflight_not_yet_materialized':{'selected_source_terms':len(selected),'selected_complete_original_paragraph_occurrences':paragraphs,'frozen_target_native_term_records':185,'original_native_paragraph_link_occurrences':len(links),'exact_native_target_link_occurrences':sum(t in terms for _,t in links),'unmatched_original_native_ID_link_occurrences':sum(t not in terms for _,t in links),'distinct_directed_native_term_pairs':len(pairs),'unmatched_literal_native_IDs':len(unmatched)},'maximum_new_download_bytes':0,'maximum_new_payload_bytes':524288,'minimum_free_bytes':6442450944,'pending_archive_limit_bytes':8589934592,'preparer_sha256':sha(Path(__file__).read_bytes()),'output':f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{len(prior_map)+1:03d}','raw_material_counters_advanced':False,'new_original_knowledge_samples_occurrences_native_assets_or_human_votes_materialized':0,'model_training':'not_performed','next_actions':['After current031 normal PR merge, read latest main handoff/iteration and this exact plan; verify the185-term source corpus and all hashes, source cache receipts/process/global lock/free disk.','Implement a separate later-source paragraph-link adapter using the accepted exact-link parser and complete parent/source/RR validation; keep this scope disjoint from the original twenty source terms/127links/72historical nulls/72resolution overlays. Do not create old-base target011 or rewrite old history.','Preserve original complete-paragraph occurrence references, labels/markup/URLs/nativeIDs/UTF8-Unicode spans and repeated links; map only exact literal IDs to the185 canonical delivered target terms. No aliases/URL decoding/casefold/semantic equivalence/crawl/asset/permission/vote inference. Excerpts/figures/API/CSS/resource pointers stay outside this separate paragraph-reference scope.','Independently reconstruct all rows/indexes/references from source with suitable boundary/mutation tests, SHA-only repeat, normal PR/expected-head merge/main readback, then immediately next bounded group among the remaining165 later source terms. No new definitions/designs/raw or Release/model-weight counters.']}
    assert not output.exists();output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps({'plan':str(output.relative_to(ROOT)),'preflight':result['preflight_not_yet_materialized'],'new_source_download_bytes':0}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--corpus',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--prior',type=Path,nargs='*',default=[]);parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);prepare(args.corpus,args.output,args.prior)
