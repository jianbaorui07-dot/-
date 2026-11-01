"""Trace later source paragraphs under a separate bounded scope; preserve the old127-link view."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_glossary_axis_controls import frozen_native_history
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_glossary_ancestry import verified_glossary_parents
from google_fonts_glossary_native_links import PATTERN, paragraph_links
from google_fonts_knowledge_source import source_ref

ROOT=Path(__file__).resolve().parents[1]
REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
SCRIPTS=['distill_google_fonts_glossary_later_native_links.py','prepare_google_fonts_later_native_links_plan.py','google_fonts_glossary_native_links.py','google_fonts_glossary_ancestry.py','distill_google_fonts_glossary_axis_controls.py','distill_google_fonts_knowledge_increment.py','google_fonts_knowledge_source.py','collect_source_font_metadata.py','distill_rico_annotation_metadata.py','distill_uswds_type_spacing.py']


def read(path):return json.loads(path.read_bytes())


def build(plan_path,output):
    plan_path=plan_path.resolve();output=output.resolve();p=read(plan_path)
    assert str(plan_path.relative_to(ROOT)).startswith('intake/discovery/')
    assert (p['source_repo'],p['source_revision'],p['data_license'],p['maximum_new_download_bytes'])==('google/fonts',REV,'CC-BY-SA-4.0',0)
    assert output==ROOT/p['output'] and re.fullmatch(r'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-[0-9]{3}',p['output'])
    assert (p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(524288,6442450944,8589934592)
    assert p['exact_original_native_link_shape']==PATTERN and p['preparer_sha256']==sha((ROOT/'scripts/prepare_google_fonts_later_native_links_plan.py').read_bytes())
    root_path=ROOT/p['existing_original_content_qualification'];assert sha(root_path.read_bytes())==p['existing_original_content_qualification_sha256'];root=read(root_path);grants={}
    for path in ('cc-by-sa/README.md','cc-by-sa/LICENSE.txt','cc-by-sa/knowledge/README.md','cc-by-sa/knowledge/contributors.textproto'):
        receipt=root['verified_files'][path];raw=(ROOT/root['cache']/receipt['git_blob_sha']).read_bytes();checked_source(raw,receipt);grants[path]=sha(raw)
        if path=='cc-by-sa/README.md':assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants['cc-by-sa/README.md']==p['explicit_grant_sha256'] and grants['cc-by-sa/LICENSE.txt']==p['license_legal_text_sha256']
    parents=p['frozen_original_glossary_manifests'];assert len(parents)==31
    qualification={**p,'prepared_parent_glossary_manifest':p['prepared_parent_original_glossary_manifest'],'prepared_parent_glossary_manifest_sha256':p['prepared_parent_original_glossary_manifest_sha256']}
    guides=p['frozen_original_guide_knowledge_manifests'];known={};old,_=verified_glossary_parents({'prior_original_glossary_manifests':parents},qualification,guides,known)
    assert (old['terms'],old['samples'],old['occurrences'],old['figures'],old['caption_font_links'])==(185,505,534,192,53)
    first=read(ROOT/next(iter(parents)));first_plan=read(ROOT/first['plan']);guide_chain=knowledge_chain(ROOT/first_plan['parent_original_guide_knowledge_manifest'],first_plan['parent_original_guide_knowledge_manifest_sha256']);assert {path:sha((ROOT/path).read_bytes()) for path,_,_ in guide_chain}==guides and len(guides)==26
    registry={};terms={};groups={};plans={};base_ids=set()
    def register(path,file,rows):
        for row in rows:
            rr=source_ref(path,file,row);key=(rr['path'],rr['record_id']);assert key not in registry;registry[key]=(row,rr)
    for path,value in parents.items():
        m,g=checked_manifest(ROOT/path,value);groups[path]=g;plans[path]=read(ROOT/m['plan'])
        for file in ('source-glossary-terms.jsonl','original-knowledge.jsonl','knowledge-occurrences.jsonl'):register(path,file,g[file])
        for row in g['source-glossary-terms.jsonl']:
            native=row['term_id_original'];assert native not in terms;terms[native]=source_ref(path,'source-glossary-terms.jsonl',row)
            if int(Path(path).parent.name.rsplit('-',1)[1])<=5:base_ids.add(native)
    for path,_,g in guide_chain:register(path,'original-knowledge.jsonl',g.get('original-knowledge.jsonl',[]))
    def resolve(rr):
        row,expected=registry[(rr['path'],rr['record_id'])];assert expected==rr;return row
    inventory_path=ROOT/p['candidate_inventory'];assert sha(inventory_path.read_bytes())==p['candidate_inventory_sha256'];inventory=read(inventory_path)
    assert (inventory['repo'],inventory['revision'],inventory['observed_term_directory_candidates'])==('google/fonts',REV,185);trees={r['term_id_original']:r['git_tree_sha'] for r in inventory['candidate_rows']};assert set(trees)==set(terms)
    assert sorted(base_ids)==p['excluded_original_base_source_term_ids'] and len(base_ids)==20
    seen={};done=set()
    for i,(path,value) in enumerate(p['prior_later_source_relation_manifests'].items(),1):
        assert path==f'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-{i:03d}/manifest.json';m,_=checked_manifest(ROOT/path,value)
        assert m['input_fingerprint']['prior_later_source_relation_manifests']==seen and m['input_fingerprint']['frozen_original_glossary_manifests']==parents
        ids=m['source_native_term_ids_original'];assert not set(ids)&(base_ids|done);done.update(ids);seen[path]=value
    assert len(seen)==int(output.name.rsplit('-',1)[1])-1
    selected=p['selected_source_native_term_ids_in_original_order'];assert 0<len(selected)<=8 and len(set(selected))==len(selected) and not set(selected)&(base_ids|done) and set(selected)<=set(terms)
    source_manifests={rr['source_manifest']:parents[rr['source_manifest']] for native in selected for rr in [terms[native]]};assert source_manifests==p['selected_source_original_glossary_manifests']
    receipts={};bodies={}
    for native in selected:
        row=resolve(terms[native]);path=row['source_body_path'];parent=plans[terms[native]['source_manifest']];receipt={**parent['sources'][path],'cache':parent['cache']};assert receipt==p['source_small_text_receipts'][path]
        raw=(ROOT/receipt['cache']/receipt['git_blob_sha']).read_bytes();checked_source(raw,receipt);assert row['source_body_sha256']==sha(raw);receipts[path]=receipt;bodies[path]=raw.decode()
    assert receipts==p['source_small_text_receipts'] and len(receipts)==p['source_small_text_members_reused_without_download']==len(selected)
    assert sum(r['bytes'] for r in receipts.values())==p['source_small_text_bytes_reused_without_download']
    history=frozen_native_history(p,p)
    fp={'plan_sha256':sha(plan_path.read_bytes()),'frozen_original_glossary_manifests':parents,'frozen_original_guide_knowledge_manifests':guides,'prior_later_source_relation_manifests':seen,'original_content_qualification_sha256':sha(root_path.read_bytes()),'original_grant_source_sha256':grants,'candidate_inventory_sha256':sha(inventory_path.read_bytes()),'original_source_body_sha256':{path:r['sha256'] for path,r in receipts.items()},**history,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=checked_manifest(output/'manifest.json',sha((output/'manifest.json').read_bytes()));assert m['input_fingerprint']==fp
        assert {path.name for path in output.iterdir()}=={'manifest.json'}|{r['path'] for r in m['outputs']}
        print(json.dumps({'state':'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification','counts':m['counts']}));return
    mf=str((output/'manifest.json').relative_to(ROOT));generated=collections.defaultdict(list);pairs=collections.defaultdict(list);unresolved=collections.defaultdict(list);paragraphs=0
    def add(file,row):
        assert all(old['sample_id']!=row['sample_id'] for old in generated[file]);generated[file].append(row);return source_ref(mf,file+'.jsonl',row)
    for path,g in groups.items():
        for occurrence in g['knowledge-occurrences.jsonl']:
            term=resolve(occurrence['source_glossary_term_ref']);native=term['term_id_original']
            if native not in selected:continue
            paragraphs+=1;occ_ref=source_ref(path,'knowledge-occurrences.jsonl',occurrence);original=resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original'];body=bodies[occurrence['source_path']]
            for link in paragraph_links(original,body,occurrence['source_span']):
                target_id=link['source_link_native_term_id_original'];target=terms.get(target_id)
                rr=add('source-native-link-occurrences',{'sample_id':'gf-glossary-later-native-link-'+digest([occ_ref,link])[:24],'source_original_paragraph_occurrence_ref':occ_ref,'source_original_knowledge_ref':occurrence['original_knowledge_ref'],'source_glossary_term_ref':occurrence['source_glossary_term_ref'],'source_native_term_id_original':native,**link,'target_existing_glossary_term_ref':target,'target_state':'exact_same_revision_canonical_native_id' if target else 'unresolved_original_literal_native_ID_no_delivered_target','source_native_link_or_instructions_executed':False,'native_id_normalized_URL_decoded_or_metadata_alias_redirected':False,'source_reference_promoted_to_new_definition_native_asset_or_human_preference':False})
                if target:pairs[(native,target_id)].append(rr)
                else:unresolved[target_id].append(rr)
    for (native,target),refs in sorted(pairs.items()):
        add('resolved-term-pair-index',{'sample_id':'gf-glossary-later-native-pair-'+digest([terms[native],terms[target]])[:24],'source_native_term_id_original':native,'target_native_term_id_original':target,'source_glossary_term_ref':terms[native],'target_existing_glossary_term_ref':terms[target],'source_link_occurrence_refs_in_original_order':refs,'source_occurrence_count':len(refs),'association_type':'literal_original_paragraph_reference_not_semantic_equivalence_or_preference'})
    for target,refs in sorted(unresolved.items()):
        add('unresolved-native-term-id-index',{'sample_id':'gf-glossary-later-unresolved-ID-'+digest([REV,target])[:24],'source_link_native_term_id_original':target,'target_existing_glossary_term_ref':None,'fixed_candidate_directory_git_tree_sha':trees.get(target),'source_link_occurrence_refs_in_original_order':refs,'source_occurrence_count':len(refs),'target_state':'original_literal_native_ID_without_delivered_same_revision_target','new_discovery_definition_or_crawl_request_inferred':False})
    links=generated['source-native-link-occurrences'];counts={'selected_source_terms':len(selected),'selected_complete_original_paragraph_occurrences':paragraphs,'frozen_target_native_term_records':len(terms),'original_native_paragraph_link_occurrences':len(links),'exact_native_target_link_occurrences':sum(r['target_existing_glossary_term_ref'] is not None for r in links),'unmatched_original_native_ID_link_occurrences':sum(r['target_existing_glossary_term_ref'] is None for r in links),'distinct_directed_native_term_pairs':len(pairs),'unmatched_literal_native_IDs':len(unresolved)}
    assert links and counts==p['preflight_not_yet_materialized']
    files={name+'.jsonl':''.join(encode(row)+'\n' for row in rows).encode() for name,rows in generated.items() if rows}
    m={'state':'later_original_glossary_native_paragraph_link_associations_prepared','source_repo':'google/fonts','source_revision':REV,'license':'CC-BY-SA-4.0','plan':str(plan_path.relative_to(ROOT)),'input_fingerprint':fp,'source_native_term_ids_original':selected,'counts':counts,'attribution':'Original Google Fonts Knowledge complete paragraph references; no individual term authors inferred.','new_source_download_bytes':0,'new_native_original_files':0,'new_original_knowledge_samples_or_occurrences':0,'new_independent_source_candidates_or_datasets':0,'new_real_human_preference_votes':0,'old_records_rewritten_or_regenerated':False,'raw_material_counters_advanced':False,'model_training':'not_performed','limitations':['Separate later-source scope excludes the original twenty source terms/127links, historical72nulls and72resolution overlays; all original glossary and guide samples remain frozen and are not regenerated or counted as new.','Only exact native IDs resolve to185same-revision delivered terms; original paragraph occurrences, markup/labels/URLs/Unicode and UTF8 spans/repeats are preserved. Unknown literal IDs stay null, without URL decoding/casefold/metadata-alias/semantic-equivalence/crawl inference.','Metadata excerpts, figures/captions, API/CSS and resource contexts are outside this complete-paragraph reference scope. Reference edges are neither definitions nor real preference votes/native assets/permissions. No original-file/Release cursor, old queue or student-weight advancement.'],'outputs':[{'path':name,'rows':len(generated[name[:-6]]),'bytes':len(raw),'sha256':sha(raw)} for name,raw in files.items()]}
    files['manifest.json']=(json.dumps(m,indent=2)+'\n').encode();size=sum(len(raw) for raw in files.values());assert size<=p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free>=p['minimum_free_bytes']+size
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.later-native-links-',dir=output.parent) as temp:
        stage=Path(temp)/'verified';stage.mkdir()
        for name,raw in files.items():(stage/name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
