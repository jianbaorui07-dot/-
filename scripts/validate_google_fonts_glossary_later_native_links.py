"""Independently reconstruct later-source paragraph links, repeats and every target/reference/index."""
import argparse
import collections
import fcntl
import hashlib
import json
from pathlib import Path

from validate_google_fonts_glossary_native_links import source_links
from validate_google_fonts_knowledge import ref
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest, frozen, sha

ROOT=Path(__file__).resolve().parents[1]
REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def read(path):return json.loads(path.read_bytes())


def validate(output):
    output=output.resolve();mf=str((output/'manifest.json').relative_to(ROOT));m,actual=frozen(output/'manifest.json');p=read(ROOT/m['plan']);fp=m['input_fingerprint']
    assert m['state']=='later_original_glossary_native_paragraph_link_associations_prepared' and (m['source_repo'],m['source_revision'],m['license'])==('google/fonts',REV,'CC-BY-SA-4.0')
    assert sha((ROOT/m['plan']).read_bytes())==fp['plan_sha256'];assert p['maximum_new_download_bytes']==0 and output==ROOT/p['output']
    assert {x.name for x in output.iterdir()}=={'manifest.json'}|{x['path'] for x in m['outputs']}
    for script,value in fp['scripts'].items():assert Path(script).name==script and sha((ROOT/'scripts'/script).read_bytes())==value
    assert p['preparer_sha256']==sha((ROOT/'scripts/prepare_google_fonts_later_native_links_plan.py').read_bytes())
    root_path=ROOT/p['existing_original_content_qualification'];assert sha(root_path.read_bytes())==fp['original_content_qualification_sha256']==p['existing_original_content_qualification_sha256'];root=read(root_path)
    def source_bytes(cache,receipt):
        raw=(cache/receipt['git_blob_sha']).read_bytes();assert len(raw)==receipt['bytes'] and sha(raw)==receipt['sha256'];assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==receipt['git_blob_sha'];return raw
    grants={}
    for path in ('cc-by-sa/README.md','cc-by-sa/LICENSE.txt','cc-by-sa/knowledge/README.md','cc-by-sa/knowledge/contributors.textproto'):
        raw=source_bytes(ROOT/root['cache'],root['verified_files'][path]);grants[path]=sha(raw)
        if path=='cc-by-sa/README.md':assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants==fp['original_grant_source_sha256'] and grants['cc-by-sa/README.md']==p['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt']==p['license_legal_text_sha256']
    parents=p['frozen_original_glossary_manifests'];assert parents==fp['frozen_original_glossary_manifests'] and list(parents)==[f'catalog/distilled/google-fonts-knowledge/glossary-original-{n:03d}/manifest.json' for n in range(1,32)]
    assert p['prepared_parent_original_glossary_manifest']==list(parents)[-1] and p['prepared_parent_original_glossary_manifest_sha256']==parents[list(parents)[-1]]
    first=read(ROOT/list(parents)[0]);first_plan=read(ROOT/first['plan']);guides=chain(ROOT/first_plan['parent_original_guide_knowledge_manifest'],first_plan['parent_original_guide_knowledge_manifest_sha256']);guide_hashes={path:sha((ROOT/path).read_bytes()) for path,_,_ in guides};assert guide_hashes==p['frozen_original_guide_knowledge_manifests']==fp['frozen_original_guide_knowledge_manifests'] and len(guides)==26
    registry={};terms={};groups={};plans={};base_ids=set();seen={};sample_hashes=set();totals=collections.Counter()
    def register(path,file,rows):
        for row in rows:
            rr=ref(path,file,row);key=(rr['path'],rr['record_id']);assert key not in registry;registry[key]=(row,rr)
    def resolve(rr):
        row,expected=registry[(rr['path'],rr['record_id'])];assert rr==expected;return row
    for path,value in parents.items():
        assert sha((ROOT/path).read_bytes())==value;old,g=frozen(ROOT/path);groups[path]=g
        assert (old['source_repo'],old['source_revision'],old['license'])==('google/fonts',REV,'CC-BY-SA-4.0') and old['raw_material_counters_advanced'] is old['old_records_rewritten_or_regenerated'] is False
        oldfp=old['input_fingerprint'];assert oldfp.get('prior_original_glossary_manifests',{})==seen and oldfp['all_frozen_original_guide_knowledge_manifests']==guide_hashes
        assert sha((ROOT/old['plan']).read_bytes())==oldfp['plan_sha256'];plan=read(ROOT/old['plan']);plans[path]=plan;assert sha((ROOT/plan['source_scope_qualification']).read_bytes())==plan['source_scope_qualification_sha256']==oldfp['source_scope_qualification_sha256']
        for script,h in oldfp['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==h
        for receipt_path,receipt in oldfp['candidate_tree_metadata_receipts'].items():raw=(ROOT/receipt_path).read_bytes();assert (len(raw),sha(raw))==(receipt['bytes'],receipt['sha256'])
        for file in ('source-glossary-terms.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl'):register(path,file,g[file])
        for row in g['source-glossary-terms.jsonl']:
            native=row['term_id_original'];assert native not in terms;terms[native]=ref(path,'source-glossary-terms.jsonl',row)
            if int(Path(path).parent.name.rsplit('-',1)[1])<=5:base_ids.add(native)
        for row in g['original-knowledge.jsonl']:assert sha(row['decoded_source_text_original'].encode())==row['exact_text_sha256'] and row['exact_text_sha256'] not in sample_hashes;sample_hashes.add(row['exact_text_sha256'])
        totals.update(terms=len(g['source-glossary-terms.jsonl']),samples=len(g['original-knowledge.jsonl']),occurrences=len(g['knowledge-occurrences.jsonl']),figures=len(g['figure-source-associations.jsonl']),caption_links=len(g.get('caption-font-metadata-reference-links.jsonl',[])));seen[path]=value
    assert (totals['terms'],totals['samples'],totals['occurrences'],totals['figures'],totals['caption_links'])==(185,505,534,192,53)
    for path,_,g in guides:register(path,'original-knowledge.jsonl',g.get('original-knowledge.jsonl',[]))
    inventory_path=ROOT/p['candidate_inventory'];assert sha(inventory_path.read_bytes())==fp['candidate_inventory_sha256']==p['candidate_inventory_sha256'];inventory=read(inventory_path);assert (inventory['repo'],inventory['revision'],inventory['observed_term_directory_candidates'])==('google/fonts',REV,185);trees={r['term_id_original']:r['git_tree_sha'] for r in inventory['candidate_rows']};assert set(trees)==set(terms)
    assert sorted(base_ids)==p['excluded_original_base_source_term_ids'] and len(base_ids)==20
    base=p['frozen_native_link_association_manifest'];assert sha((ROOT/base).read_bytes())==p['frozen_native_link_association_manifest_sha256']==fp['frozen_native_link_association_manifest_sha256'];_,bg=frozen(ROOT/base);links=bg['source-native-link-occurrences.jsonl'];assert len(links)==127 and sum(r['target_existing_glossary_term_ref'] is None for r in links)==72
    history=p['frozen_native_target_resolution_manifests'];assert history==fp['frozen_native_target_resolution_manifests'];old_resolutions=0
    for path,value in history.items():
        assert sha((ROOT/path).read_bytes())==value;_,g=frozen(ROOT/path);old_resolutions+=len(g['native-target-resolution-overlays.jsonl'])
    assert len(history)==10 and old_resolutions==72
    previous=p['prior_later_source_relation_manifests'];assert previous==fp['prior_later_source_relation_manifests'];prior={};done=set()
    for i,(path,value) in enumerate(previous.items(),1):
        assert path==f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json' and sha((ROOT/path).read_bytes())==value;old,_=frozen(ROOT/path);assert old['input_fingerprint']['prior_later_source_relation_manifests']==prior and old['input_fingerprint']['frozen_original_glossary_manifests']==parents;ids=old['source_native_term_ids_original'];assert not set(ids)&(base_ids|done);done.update(ids);prior[path]=value
    assert len(previous)==int(output.name.rsplit('-',1)[1])-1
    selected=p['selected_source_native_term_ids_in_original_order'];assert selected==m['source_native_term_ids_original'] and 0<len(selected)<=8 and len(selected)==len(set(selected)) and not set(selected)&(base_ids|done)
    assert {terms[native]['source_manifest']:parents[terms[native]['source_manifest']] for native in selected}==p['selected_source_original_glossary_manifests']
    receipts={};bodies={}
    for native in selected:
        term=resolve(terms[native]);path=term['source_body_path'];plan=plans[terms[native]['source_manifest']];receipt={**plan['sources'][path],'cache':plan['cache']};assert receipt==p['source_small_text_receipts'][path] and receipt['repo']=='google/fonts' and receipt['revision']==REV;raw=source_bytes(ROOT/receipt['cache'],receipt);assert sha(raw)==term['source_body_sha256'];receipts[path]=receipt;bodies[path]=raw.decode()
    assert receipts==p['source_small_text_receipts'] and len(receipts)==p['source_small_text_members_reused_without_download']==len(selected)
    assert sum(r['bytes'] for r in receipts.values())==p['source_small_text_bytes_reused_without_download'];assert {path:r['sha256'] for path,r in receipts.items()}==fp['original_source_body_sha256']
    expected=collections.defaultdict(list);pairs=collections.defaultdict(list);unknown=collections.defaultdict(list);paragraphs=0
    def append(file,row):
        assert all(r['sample_id']!=row['sample_id'] for r in expected[file]);expected[file].append(row);return ref(mf,file+'.jsonl',row)
    for path,g in groups.items():
        for occurrence in g['knowledge-occurrences.jsonl']:
            native=resolve(occurrence['source_glossary_term_ref'])['term_id_original']
            if native not in selected:continue
            paragraphs+=1;orr=ref(path,'knowledge-occurrences.jsonl',occurrence);original=resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original']
            for link in source_links(original,bodies[occurrence['source_path']],occurrence['source_span']):
                target=link['source_link_native_term_id_original'];rr=append('source-native-link-occurrences',{'sample_id':'gf-glossary-later-native-link-'+digest([orr,link])[:24],'source_original_paragraph_occurrence_ref':orr,'source_original_knowledge_ref':occurrence['original_knowledge_ref'],'source_glossary_term_ref':occurrence['source_glossary_term_ref'],'source_native_term_id_original':native,**link,'target_existing_glossary_term_ref':terms.get(target),'target_state':'exact_same_revision_canonical_native_id' if target in terms else 'unresolved_original_literal_native_ID_no_delivered_target','source_native_link_or_instructions_executed':False,'native_id_normalized_URL_decoded_or_metadata_alias_redirected':False,'source_reference_promoted_to_new_definition_native_asset_or_human_preference':False})
                if target in terms:pairs[(native,target)].append(rr)
                else:unknown[target].append(rr)
    for (native,target),rr in sorted(pairs.items()):append('resolved-term-pair-index',{'sample_id':'gf-glossary-later-native-pair-'+digest([terms[native],terms[target]])[:24],'source_native_term_id_original':native,'target_native_term_id_original':target,'source_glossary_term_ref':terms[native],'target_existing_glossary_term_ref':terms[target],'source_link_occurrence_refs_in_original_order':rr,'source_occurrence_count':len(rr),'association_type':'literal_original_paragraph_reference_not_semantic_equivalence_or_preference'})
    for native,rr in sorted(unknown.items()):append('unresolved-native-term-id-index',{'sample_id':'gf-glossary-later-unresolved-ID-'+digest([REV,native])[:24],'source_link_native_term_id_original':native,'target_existing_glossary_term_ref':None,'fixed_candidate_directory_git_tree_sha':trees.get(native),'source_link_occurrence_refs_in_original_order':rr,'source_occurrence_count':len(rr),'target_state':'original_literal_native_ID_without_delivered_same_revision_target','new_discovery_definition_or_crawl_request_inferred':False})
    assert set(actual)=={file+'.jsonl' for file,rows in expected.items() if rows}
    for file,rows in expected.items():assert rows==actual.get(file+'.jsonl',[]),file
    for file,rows in actual.items():register(mf,file,rows)
    def references(value):
        if isinstance(value,dict):
            if set(value)=={'source_manifest','path','record_id','record_sha256'}:resolve(value)
            for child in value.values():references(child)
        elif isinstance(value,list):
            for child in value:references(child)
    for rows in actual.values():
        for row in rows:references(row)
    links=expected['source-native-link-occurrences'];counts={'selected_source_terms':len(selected),'selected_complete_original_paragraph_occurrences':paragraphs,'frozen_target_native_term_records':len(terms),'original_native_paragraph_link_occurrences':len(links),'exact_native_target_link_occurrences':sum(r['target_existing_glossary_term_ref'] is not None for r in links),'unmatched_original_native_ID_link_occurrences':sum(r['target_existing_glossary_term_ref'] is None for r in links),'distinct_directed_native_term_pairs':len(pairs),'unmatched_literal_native_IDs':len(unknown)};assert links and counts==m['counts']==p['preflight_not_yet_materialized']
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']==524288 and p['minimum_free_bytes']==6442450944 and p['pending_archive_limit_bytes']==8589934592
    assert all(m[k]==0 for k in ('new_source_download_bytes','new_native_original_files','new_original_knowledge_samples_or_occurrences','new_independent_source_candidates_or_datasets','new_real_human_preference_votes')) and m['raw_material_counters_advanced'] is m['old_records_rewritten_or_regenerated'] is False and m['model_training']=='not_performed'
    return {'state':'complete_independent_later_source_paragraph_native_ID_link_repeat_target_reference_and_pair_index_audit_passed','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts':counts,'all_original_source_body_bytes_paragraph_occurrences_labels_URLs_native_IDs_spans_repeats_targets_and_all_record_refs_independently_reconstructed':True,'frozen_185_term_31_glossary_26_guide_and_original_127_link_72_null_72_overlay_scope_verified_without_regeneration':True,'source_shape_parser':'Independent native URL cursor/label span reconstruction; no producer import or network/source execution.','source_native_alias_crawl_asset_permission_preference_or_new_definition_inferred':False,'validator_sha256':sha(Path(__file__).read_bytes()),'validator_native_link_helper_sha256':sha((ROOT/'scripts/validate_google_fonts_glossary_native_links.py').read_bytes())}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output);raw=(json.dumps(result,indent=2)+'\n').encode()
        if args.report.exists():assert args.report.read_bytes()==raw
        else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
        print(json.dumps(result))
