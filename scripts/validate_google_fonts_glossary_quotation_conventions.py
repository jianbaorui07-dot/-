#!/usr/bin/env python3
"""Independently reconstruct original glossary text, metadata, contexts and exact references."""
import argparse
import ast
import collections
import fcntl
import hashlib
import json
from pathlib import Path
import re

from validate_google_fonts_glossary_increment_source import gaps,glossary_asset_path,metadata_fields
from validate_google_fonts_glossary_quotation_conventions_source import body_parts,original_plural_caption_anchors
from validate_google_fonts_knowledge import ref
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest,frozen,sha,span

ROOT=Path(__file__).resolve().parents[1]
REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
PREFIX='cc-by-sa/knowledge/glossary/terms/'


def validate(output):
    output=output.resolve();mf=str((output/'manifest.json').relative_to(ROOT));m,g=frozen(output/'manifest.json');p=json.loads((ROOT/m['plan']).read_bytes());fp=m['input_fingerprint']
    assert (m['source_repo'],m['source_revision'],m['license'])==(p['source_repo'],p['source_revision'],'CC-BY-SA-4.0')==('google/fonts',REV,'CC-BY-SA-4.0')
    assert fp['plan_sha256']==sha((ROOT/m['plan']).read_bytes()) and p['maximum_new_download_bytes']==0
    assert output==ROOT/p['output'] and {file.name for file in output.iterdir()}=={'manifest.json'}|{entry['path'] for entry in m['outputs']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    qpath=p['source_scope_qualification'];assert qpath==m['source_scope_qualification'] and sha((ROOT/qpath).read_bytes())==p['source_scope_qualification_sha256']==fp['source_scope_qualification_sha256'];q=json.loads((ROOT/qpath).read_bytes())
    assert (q['repo'],q['revision'],q['data_license'])==('google/fonts',REV,'CC-BY-SA-4.0') and isinstance(q['source_scope_holds_and_exclusions'],list)
    assert sha((ROOT/q['existing_original_content_qualification']).read_bytes())==q['existing_original_content_qualification_sha256']==fp['root_original_content_qualification_sha256'];root=json.loads((ROOT/q['existing_original_content_qualification']).read_bytes());root_cache=ROOT/root['cache']
    def source_bytes(cache,source):
        raw=(cache/source['git_blob_sha']).read_bytes();assert len(raw)==source['bytes'] and sha(raw)==source['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==source['git_blob_sha'];return raw
    grants={}
    for path in ['cc-by-sa/README.md','cc-by-sa/LICENSE.txt','cc-by-sa/knowledge/README.md','cc-by-sa/knowledge/contributors.textproto']:
        source=root['verified_files'][path];raw=source_bytes(root_cache,source);grants[path]=source['sha256']
        if path=='cc-by-sa/README.md':assert 'Everything within this folder structure is covered by that license.' in raw.decode() and 'Attribution ShareAlike 4.0' in raw.decode()
    assert grants==fp['grant_registry_original_source_sha256'] and q['explicit_grant_sha256']==root['explicit_grant_sha256']==grants['cc-by-sa/README.md']
    assert q['license_legal_text_sha256']==root['license_legal_text_sha256']==grants['cc-by-sa/LICENSE.txt']
    cache=ROOT/p['cache'];sources=json.loads((cache/'source-files.json').read_bytes());assert sources==p['sources']==q['verified_files'];texts={}
    for path,source in sources.items():
        assert path.startswith(PREFIX) and Path(path).name in ('content.md','term.textproto') and (source['repo'],source['revision'])==('google/fonts',REV)
        texts[path]=source_bytes(cache,source).decode()
    assert len(sources)==q['source_text_member_count']==2*len(p['selected_terms_in_original_review_order']) and 0<len(sources)<=16
    assert sum(source['bytes'] for source in sources.values())==q['source_text_bytes']==p['source_text_bytes_already_collected_and_verified']<=65536
    assert all(0<source['bytes']<=16384 for source in sources.values())
    assert sha((ROOT/q['collector']).read_bytes())==q['collector_sha256'] and sha((ROOT/q['collector_verified_cache_helper']).read_bytes())==q['collector_verified_cache_helper_sha256']
    assert fp['source_original_sha256']=={path:source['sha256'] for path,source in sources.items()}
    assert sha((ROOT/p['candidate_inventory']).read_bytes())==fp['candidate_inventory_sha256']==p['candidate_inventory_sha256']==q['candidate_inventory_sha256'];inventory=json.loads((ROOT/p['candidate_inventory']).read_bytes())
    assert (inventory['repo'],inventory['revision'],inventory['observed_term_directory_candidates'])==('google/fonts',REV,185)
    assert q['candidate_term_tree_metadata_receipts']==fp['candidate_tree_metadata_receipts']
    for path,source in q['candidate_term_tree_metadata_receipts'].items():
        file=(ROOT/path).resolve();assert file.is_relative_to(cache.resolve());raw=file.read_bytes();assert (len(raw),sha(raw))==(source['bytes'],source['sha256'])
    terms_tree=json.loads((ROOT/q['root_candidate_tree_cache']/'glossary-terms-tree.json').read_bytes());assert terms_tree['truncated'] is False and terms_tree['sha']==inventory['term_directory_tree_sha']=='d3b8790ee41835935176f952e9fb1de153a6572c' and len(terms_tree['tree'])==185
    assert [(row['path'],row['sha']) for row in terms_tree['tree']]==[(row['term_id_original'],row['git_tree_sha']) for row in inventory['candidate_rows']]
    parents=chain(ROOT/p['parent_original_guide_knowledge_manifest'],p['parent_original_guide_knowledge_manifest_sha256']);guide_hashes={path:sha((ROOT/path).read_bytes()) for path,_,_ in parents}
    assert guide_hashes==p['all_frozen_original_guide_knowledge_manifests']==fp['all_frozen_original_guide_knowledge_manifests'] and len(parents)==26
    registry={};known={};articles=collections.defaultdict(list);old_occurrences=old_modules=0
    def add(path,parts,identity='sample_id'):
        for file,rows in parts.items():
            for row in rows:
                rr=ref(path,file,row,identity);key=(rr['path'],rr['record_id']);assert key not in registry;registry[key]=(row,rr)
    def resolve(reference):
        row,expected=registry[(reference['path'],reference['record_id'])];assert reference==expected;return row
    for path,old,parts in parents:
        add(path,parts);old_occurrences+=len(parts.get('knowledge-occurrences.jsonl',[]));old_modules+=len(parts.get('source-modules.jsonl',[]))
        for row in parts.get('original-knowledge.jsonl',[]):
            h=row['exact_text_sha256'];assert h==sha(row['decoded_source_text_original'].encode()) and h not in known;known[h]=ref(path,'original-knowledge.jsonl',row)
        for row in parts.get('source-articles.jsonl',[]):articles[row['lesson_id_original']].append((path,row))
        if 'source_boundary_refinement' in old:assert sha((ROOT/old['source_boundary_refinement']).read_bytes())==old['input_fingerprint']['source_boundary_refinement_sha256']
    assert (len(known),old_occurrences,len(articles),old_modules)==(1277,1283,85,10)
    prior_glossary=p['prior_original_glossary_manifests'];paths=list(prior_glossary)
    assert paths==[f'catalog/distilled/google-fonts-knowledge/glossary-original-{i:03d}/manifest.json' for i in range(1,len(paths)+1)] and paths
    assert fp['prior_original_glossary_manifests']==q['prior_original_glossary_manifests']==prior_glossary
    assert paths[-1]==q['prepared_parent_glossary_manifest'] and prior_glossary[paths[-1]]==q['prepared_parent_glossary_manifest_sha256']
    prior_glossary_counts=collections.Counter();seen_glossary={};prior_term_ids=set()
    for path,h in prior_glossary.items():
        assert sha((ROOT/path).read_bytes())==h;old,parts=frozen(ROOT/path);add(path,parts)
        assert (old['source_repo'],old['source_revision'],old['license'])==('google/fonts',REV,'CC-BY-SA-4.0') and old['input_fingerprint']['all_frozen_original_guide_knowledge_manifests']==guide_hashes
        assert sha((ROOT/old['plan']).read_bytes())==old['input_fingerprint']['plan_sha256']
        previous_plan=json.loads((ROOT/old['plan']).read_bytes())
        assert sha((ROOT/previous_plan['source_scope_qualification']).read_bytes())==old['input_fingerprint']['source_scope_qualification_sha256']==previous_plan['source_scope_qualification_sha256']
        assert old['input_fingerprint'].get('prior_original_glossary_manifests',{})==seen_glossary
        assert old['raw_material_counters_advanced'] is old['old_records_rewritten_or_regenerated'] is False and old['model_training']=='not_performed'
        for term in parts['source-glossary-terms.jsonl']:
            identity=(term['source_repo'],term['source_revision'],term['term_id_original']);assert identity not in prior_term_ids;prior_term_ids.add(identity)
        seen_glossary[path]=h
        for script,value in old['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==value
        for receipt_path,receipt in old['input_fingerprint']['candidate_tree_metadata_receipts'].items():
            raw=(ROOT/receipt_path).read_bytes();assert (len(raw),sha(raw))==(receipt['bytes'],receipt['sha256'])
        prior_glossary_counts.update(samples=len(parts['original-knowledge.jsonl']),occurrences=len(parts['knowledge-occurrences.jsonl']),terms=len(parts['source-glossary-terms.jsonl']),figures=len(parts['figure-source-associations.jsonl']),caption_font_links=len(parts.get('caption-font-metadata-reference-links.jsonl',[])))
        for row in parts['original-knowledge.jsonl']:assert row['exact_text_sha256'] not in known;known[row['exact_text_sha256']]=ref(path,'original-knowledge.jsonl',row)
    assert len(known)==1486 and (prior_glossary_counts['samples'],prior_glossary_counts['occurrences'],prior_glossary_counts['terms'])==(209,213,76)
    assert not q['source_scope_holds_and_exclusions'] and len(q['source_complete_quotation_convention_contexts'])==1
    base=p['frozen_native_link_association_manifest'];base_hash=p['frozen_native_link_association_manifest_sha256'];native_history=p['frozen_native_target_resolution_manifests']
    assert (base,base_hash,native_history)==(q['frozen_native_link_association_manifest'],q['frozen_native_link_association_manifest_sha256'],q['frozen_native_target_resolution_manifests'])
    assert fp['frozen_native_link_association_manifest_sha256']==base_hash and fp['frozen_native_target_resolution_manifests']==native_history
    assert list(native_history)==[f'catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{i:03d}/manifest.json' for i in range(1,11)]
    prior_native={};native_groups={}
    for path,h in {base:base_hash,**native_history}.items():
        assert sha((ROOT/path).read_bytes())==h;old,parts=frozen(ROOT/path);native_groups[path]=parts
        assert (old['source_repo'],old['source_revision'],old['license'])==('google/fonts',REV,'CC-BY-SA-4.0')
        for script,value in old['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==value
        assert old['raw_material_counters_advanced'] is False and old['model_training']=='not_performed'
        assert sha((ROOT/old['plan']).read_bytes())==old['input_fingerprint']['plan_sha256']
        old_plan=json.loads((ROOT/old['plan']).read_bytes())
        assert sha((ROOT/old_plan['source_scope_qualification']).read_bytes())==old_plan['source_scope_qualification_sha256']==old['input_fingerprint']['source_scope_qualification_sha256']
        if path!=base:
            assert old['historical_null_target_records_or_indexes_rewritten'] is False
            assert old['input_fingerprint']['frozen_base_native_link_manifest_sha256']==base_hash
            assert old['input_fingerprint'].get('prior_native_target_resolution_manifests',{})==prior_native
            prior_native[path]=h
        else:assert old['old_records_rewritten_or_regenerated'] is False
    base_links=native_groups[base]['source-native-link-occurrences.jsonl']
    assert len(base_links)==127 and sum(row['target_existing_glossary_term_ref'] is None for row in base_links)==72
    assert sum(len(native_groups[path]['native-target-resolution-overlays.jsonl']) for path in native_history)==72
    assert fp['old_source_profile_resolution_manifests']==p['old_source_profile_resolution_manifests'];old_edges=old_indexes=0
    for path,h in p['old_source_profile_resolution_manifests'].items():
        assert sha((ROOT/path).read_bytes())==h;old,parts=frozen(ROOT/path)
        for script,value in old['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==value
        assert (old['source_repo'],old['source_revision'])==('google/fonts',REV) and old['old_artifacts_rewritten'] is False and old['model_training']=='not_performed'
        old_edges+=len(parts['original-unresolved-profile-resolution-overlays.jsonl']);old_indexes+=len(parts['original-context-resolution-index-deltas.jsonl'])
        if 'derived_payload_boundary_refinement' in old:assert sha((ROOT/old['derived_payload_boundary_refinement']).read_bytes())==old['input_fingerprint']['current_derived_payload_boundary_refinement_sha256']
        for boundary,value in old['input_fingerprint'].get('frozen_prior_payload_boundary_refinements',{}).items():assert sha((ROOT/boundary).read_bytes())==value
    assert (len(p['old_source_profile_resolution_manifests']),old_edges,old_indexes)==(9,34,31)
    assert p['old_source_profile_resolution_manifests'][p['frozen_current_source_profile_resolution_manifest']]==p['frozen_current_source_profile_resolution_manifest_sha256']
    assert p['old_original_guide_mention_reference_overlays']==fp['old_original_guide_mention_reference_overlays'];old_mentions=old_direct=old_unresolved=0
    for path,h in p['old_original_guide_mention_reference_overlays'].items():
        assert sha((ROOT/path).read_bytes())==h;_,parts=frozen(ROOT/path);old_mentions+=len(parts['source-font-mentions.jsonl']);old_direct+=len(parts['mention-profile-reference-links.jsonl']);old_unresolved+=len(parts['scope-unresolved-font-mentions.jsonl'])
    assert (old_mentions,old_direct,old_unresolved)==(105,67,38)
    font_path=p['frozen_caption_font_profile_manifest'];assert sha((ROOT/font_path).read_bytes())==p['frozen_caption_font_profile_manifest_sha256']==fp['frozen_caption_font_profile_manifest_sha256'];font_m,font_g=frozen(ROOT/font_path);add(font_path,{'family-profiles.jsonl':font_g['family-profiles.jsonl']},'profile_id');font=resolve(p['literal_caption_font_profile_reference'])
    assert font['name']=='Source Serif 4' and font['metadata_reference']['revision']==REV and font['native_font_availability_rechecked'] is font['native_variant_or_visual_verification_performed'] is False
    assert font_m['native_fonts_downloaded']==font_m['formal_font_profiles_promoted']==0
    font_targets={};target_fp={};target_manifests={}
    assert list(p['plural_caption_metadata_targets'])==['EB Garamond','Space Grotesk','Noto Sans'] and p['plural_caption_metadata_targets']==q['plural_caption_metadata_targets']
    for name,spec in p['plural_caption_metadata_targets'].items():
        path=spec['source_manifest'];assert sha((ROOT/path).read_bytes())==spec['manifest_sha256'];target,parts=frozen(ROOT/path)
        assert (target['source_repo'],target['source_revision'])==('google/fonts',REV) and target['native_fonts_downloaded']==target['formal_font_profiles_promoted']==0
        add(path,{'family-profiles.jsonl':parts['family-profiles.jsonl']},'profile_id');profile=resolve(spec['profile_reference']);assert profile['name']==name
        assert profile['native_font_availability_rechecked'] is profile['native_variant_or_visual_verification_performed'] is False
        originals={}
        for reference in (profile['metadata_reference'],profile['family_notice_reference']):
            assert (reference['repo'],reference['revision'])==('google/fonts',REV) and target['inputs'][reference['path']]==reference['sha256']
            source_bytes(ROOT/spec['original_source_cache'],reference);originals[reference['path']]=reference['sha256']
        if name=='Space Grotesk':
            assert spec['review_state_before_current_PR']=='new_independently_validated_source_metadata_in_same_review'
            assert sha((ROOT/spec['independent_validation']).read_bytes())==spec['independent_validation_sha256'];report=json.loads((ROOT/spec['independent_validation']).read_bytes())
            assert report['manifest_sha256']==spec['manifest_sha256'] and report['source_only_profiles']==1 and report['native_fonts_downloaded']==0
            assert report['validator_sha256']==sha((ROOT/'scripts/validate_source_font_metadata_batch.py').read_bytes()) and report['independent_literal_source_helper_sha256']==sha((ROOT/'scripts/google_fonts_family_language_comments.py').read_bytes())
        else:assert spec['review_state_before_current_PR']=='accepted_on_prior_main'
        target_fp[name]={'manifest_sha256':spec['manifest_sha256'],'profile_reference':spec['profile_reference'],'original_source_sha256':originals,'review_state_before_current_PR':spec['review_state_before_current_PR'],'independent_validation_sha256':spec.get('independent_validation_sha256')}
        font_targets[name]=(profile,spec['profile_reference'],spec['review_state_before_current_PR']);target_manifests[path]=spec['manifest_sha256']
    assert target_fp==fp['current_literal_plural_caption_metadata_targets']
    caption_manifests={font_path:p['frozen_caption_font_profile_manifest_sha256']};caption_manifests.update(target_manifests)
    contexts=q['source_complete_quotation_convention_contexts'];prior_context_reuses=[0]*len(contexts);prior_list_reuses=0
    def strings(value):
        if isinstance(value,str):yield value
        elif isinstance(value,dict):
            for child in value.values():yield from strings(child)
        elif isinstance(value,list):
            for child in value:yield from strings(child)
    for path,value in {**guide_hashes,**prior_glossary}.items():
        assert sha((ROOT/path).read_bytes())==value;old,parts=frozen(ROOT/path);old_fp=old['input_fingerprint']
        for original in strings(list(parts.values())):
            for i,context in enumerate(contexts):prior_context_reuses[i]+=original==context['original_source_markup']
            prior_list_reuses+=original==contexts[0]['source_list_original_markup']
        caption_manifests.update(old_fp.get('prior_caption_font_metadata_manifests',{}))
        if 'accepted_caption_font_profile_manifest_sha256' in old_fp:
            caption_manifests[old_fp['accepted_caption_font_profile_ref']['source_manifest']]=old_fp['accepted_caption_font_profile_manifest_sha256']
    assert prior_context_reuses==fp['exact_prior_complete_new_context_string_reuses']==[0]
    assert prior_list_reuses==fp['exact_prior_purpose_list_string_reuses']==p['preflight_not_yet_materialized']['exact_prior_quotation_convention_list_markup_string_reuses']==0
    assert caption_manifests==fp['prior_caption_font_metadata_manifests']
    for path,value in caption_manifests.items():assert sha((ROOT/path).read_bytes())==value;frozen(ROOT/path)
    expected=collections.defaultdict(list);refs=dict(known);reused=0
    def append(file,row):
        assert all(old['sample_id']!=row['sample_id'] for old in expected[file]);expected[file].append(row);return ref(mf,file+'.jsonl',row)
    def provenance(path):
        source=sources[path];return {'source_repo':'google/fonts','source_revision':REV,'source_path':path,'source_git_blob_sha':source['git_blob_sha'],'source_file_sha256':source['sha256']}
    for selection in p['selected_terms_in_original_review_order']:
        term_id=selection['term_id_original'];metadata_path=selection['metadata_path'];body_path=selection['body_path'];assert (metadata_path,body_path)==(PREFIX+term_id+'/term.textproto',PREFIX+term_id+'/content.md')
        assert ('google/fonts',REV,term_id) not in prior_term_ids
        tree=json.loads((cache/(term_id+'-tree.json')).read_bytes());assert tree['truncated'] is False and tree['sha']==selection['source_term_tree_sha']==next(row['sha'] for row in terms_tree['tree'] if row['path']==term_id)
        for path in (metadata_path,body_path):
            item=next(item for item in tree['tree'] if item['path']==Path(path).name);assert (item['type'],item['sha'],item['size'])==('blob',sources[path]['git_blob_sha'],sources[path]['bytes'])
        text=texts[body_path];fields=metadata_fields(texts[metadata_path]);name=next(field['decoded_value_original'] for field in fields if field['source_field_original']=='name');assert name==selection['source_term_name_original']
        term={'sample_id':'gf-glossary-original-term-'+digest(['google/fonts',REV,metadata_path,sources[metadata_path]['sha256']])[:24],**provenance(metadata_path),
            'term_id_original':term_id,'source_term_name_original':name,'source_fields_original_in_order':fields,'source_body_path':body_path,'source_body_sha256':sources[body_path]['sha256'],
            'per_term_author_fields_present':False,'per_term_author_or_global_contributor_link_inferred':False,'original_metadata_excerpt_is_separate_from_complete_body_paragraphs':True,
            'official_train_test_split_original':None,'source_values_or_field_order_rewritten':False,'license':'CC-BY-SA-4.0'}
        tr=append('source-glossary-terms',term);ordered=[];positions=[];metadata_context_refs=[];quality_refs=[]
        for index,field in enumerate(fields):
            if field['source_field_original']=='related_lessons':
                lesson=field['decoded_value_original'];assert len(articles[lesson])==1;path,article=articles[lesson][0];ar=ref(path,'source-articles.jsonl',article)
                append('term-existing-guide-relations',{'sample_id':'gf-glossary-original-related-guide-'+digest([tr,index,field,ar])[:24],'source_glossary_term_ref':tr,
                    'source_metadata_field_position':index,'source_original_related_lesson_field':field,'related_lesson_id_original':lesson,'existing_original_guide_article_ref':ar,
                    'existing_guide_article_rewritten_or_new_guide_inferred':False,'native_lesson_id_normalized_or_relationship_invented':False})
            if field['source_field_original']=='alt_ids':
                metadata_context_refs.append(append('original-alt-id-metadata-contexts',{'sample_id':'gf-glossary-original-alt-id-metadata-'+digest([tr,index,field])[:24],
                    'source_glossary_term_ref':tr,'source_metadata_field_position':index,'source_original_alt_id_field':field,
                    'association_type':'publisher_declared_alternate_native_term_id_metadata_only',
                    'semantic_term_merge_profile_alias_or_navigation_action_inferred':False,'source_alt_id_promoted_to_crawler_next_work':False}))
            if field['source_field_original']=='related_content_urls':
                metadata_context_refs.append(append('inert-related-content-url-contexts',{'sample_id':'gf-glossary-original-inert-content-URL-'+digest([tr,index,field])[:24],
                    'source_glossary_term_ref':tr,'source_metadata_field_position':index,'source_original_related_content_url_field':field,
                    'external_content_downloaded_embedded_or_executed':False,'outside_video_license_native_availability_duration_or_preference_inferred':False}))
        contexts=[row for row in q['source_complete_quotation_convention_contexts'] if row['source_path']==body_path]
        prose,figures=body_parts(text,contexts)
        for context in contexts:
            assert context['source_file_sha256']==sources[body_path]['sha256'] and context['term_id_original']==term_id
            rr=append('original-quotation-convention-contexts',{'sample_id':'gf-glossary-complete-quotation-conventions-'+digest([tr,context])[:24],**provenance(body_path),
                'source_glossary_term_ref':tr,**context,'license':'CC-BY-SA-4.0',
                'source_lead_or_language_item_promoted_to_standalone_paragraph_or_universal_rule':False,'source_font_profile_or_independent_language_rule_inferred':False})
            position=context['source_span'];ordered.append((position['unicode_start'],{'source_block_kind':'complete_original_style_guide_paragraph_and_language_conventions_list','source_record_ref':rr}));positions.append((position['unicode_start'],position['unicode_end']))
        for specification in q['source_text_quality_observations']:
            if specification['source_path']!=body_path:continue
            assert specification['source_file_sha256']==sources[body_path]['sha256'] and specification['source_text_repaired'] is False and specification['suggested_text_replacement'] is None and specification['svg_pixels_code_or_browser_behavior_independently_tested'] is False
            for occurrence in specification['original_literal_occurrences']:
                position=occurrence['source_span'];a,b=position['unicode_start'],position['unicode_end'];assert text[a:b]==occurrence['literal_original'] and span(text,a,b)==position
            quality_refs.append(append('source-text-quality-observations',{'sample_id':'gf-glossary-original-literal-wording-'+digest([tr,specification])[:24],
                'source_glossary_term_ref':tr,**specification,'scope':'original_source_literal_wording_and_whitespace_only'}))
        for original,position in prose:
            h=sha(original.encode());kr=refs.get(h)
            if kr is None:
                kr=append('original-knowledge',{'sample_id':'gf-glossary-original-knowledge-'+digest(['google/fonts',REV,h])[:24],'decoded_source_text_original':original,'exact_text_sha256':h,
                    'license':'CC-BY-SA-4.0','original_text_rewritten':False,'source_instructions_executed':False,'universal_aesthetic_or_independently_measured_truth':False});refs[h]=kr
            else:reused+=1
            rr=append('knowledge-occurrences',{'sample_id':'gf-glossary-original-occurrence-'+digest([body_path,sources[body_path]['sha256'],position])[:24],**provenance(body_path),
                'source_glossary_term_ref':tr,'source_span':position,'original_knowledge_ref':kr,'attribution_scope':'original_Google_Fonts_Knowledge_folder_no_term_author_field_provided','source_qualifications_rewritten_or_generalized':False})
            ordered.append((position['unicode_start'],{'source_block_kind':'complete_original_author_prose','source_record_ref':rr}));positions.append((position['unicode_start'],position['unicode_end']))
        for original in figures:
            position=original['source_figure_span'];row={'sample_id':'gf-glossary-original-figure-reference-'+digest(['google/fonts',REV,body_path,original])[:24],**provenance(body_path),
                'source_glossary_term_ref':tr,**original,'source_asset_path_in_repository':glossary_asset_path(body_path,original['image_path_original']),
                'native_image_asset_bytes_available_or_checksum_verified':False,'source_alt_caption_independently_visually_verified':False,'source_asset_or_markup_executed':False,'native_font_permission_or_independent_design_inferred':False}
            fr=append('figure-source-associations',row);ordered.append((position['unicode_start'],{'source_block_kind':'inert_source_figure_alt_and_caption','source_record_ref':fr}));positions.append((position['unicode_start'],position['unicode_end']))
            for anchor in original_plural_caption_anchors(original['source_caption_text_original']):
                target,target_ref,review_state=font_targets[anchor['name_original']];assert target['name']==anchor['name_original'];base=original['source_caption_span']['unicode_start']
                append('caption-font-metadata-reference-links',{'sample_id':'gf-glossary-original-caption-font-reference-'+digest([fr,anchor,target_ref])[:24],
                    'source_glossary_term_ref':tr,'source_figure_ref':fr,'source_visible_font_name_original':anchor['name_original'],'source_url_original':anchor['url_original'],
                    'source_visible_font_name_span':span(text,base+anchor['name_start'],base+anchor['name_end']),'source_url_span':span(text,base+anchor['url_start'],base+anchor['url_end']),
                    'same_revision_source_only_font_metadata_ref':target_ref,'metadata_target_review_state_before_current_PR':review_state,
                    'association_type':'literal_same_revision_plural_source_caption_declaration_to_source_metadata_only',
                    'URL_decoded_fuzzy_or_casefolded_label_matching':False,'caption_promoted_to_visual_font_identity_native_permission_or_preference':False,
                    'old_original_guide_mentions_or_resolution_edges_rewritten':False})
        append('term-training-contexts',{'sample_id':'gf-glossary-original-training-context-'+digest(tr)[:24],'source_glossary_term_ref':tr,
            'source_block_refs_in_original_order':[value for _,value in sorted(ordered,key=lambda value:value[0])],'original_whitespace_gap_contexts':gaps(text,positions),'source_additional_metadata_context_refs':metadata_context_refs,'source_text_quality_observation_refs':quality_refs,
            'source_quote_or_editorial_gaps_are_explicit':True,'raw_article_file_copied_or_source_text_rewritten':False,'native_image_training_readiness_or_human_preference_vote_inferred':False})
    tree=ast.parse((ROOT/'scripts/prepare_distillation.py').read_text());topic_assignments=[node.value for node in tree.body if isinstance(node,ast.Assign) and any(isinstance(target,ast.Name) and target.id=='TOPICS' for target in node.targets)];assert len(topic_assignments)==1;rules=ast.literal_eval(topic_assignments[0])
    for row in expected['original-knowledge']:
        for topic,label,pattern in rules:
            matches=[{'unicode_start':match.start(),'unicode_end':match.end(),'exact_match_original':match.group()} for match in re.finditer(pattern,row['decoded_source_text_original'],re.I)]
            if matches:append('literal-topic-index',{'sample_id':'gf-glossary-original-literal-topic-'+digest([row['sample_id'],topic,matches])[:24],
                'original_knowledge_ref':ref(mf,'original-knowledge.jsonl',row),'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':matches,
                'independently_verified_semantics_palette_WCAG_or_preference_inferred':False})
    assert {file+'.jsonl' for file,rows in expected.items() if rows}==set(g)
    for file,rows in expected.items():
        if rows:assert rows==g[file+'.jsonl'],file
    add(mf,g)
    def check_references(value):
        if isinstance(value,dict):
            if set(value)=={'source_manifest','path','record_id','record_sha256'}:resolve(value)
            for child in value.values():check_references(child)
        elif isinstance(value,list):
            for child in value:check_references(child)
    for rows in g.values():
        for row in rows:check_references(row)
    counts={'new_original_glossary_term_metadata_records':len(expected['source-glossary-terms']),'new_original_literal_metadata_field_occurrences':sum(len(row['source_fields_original_in_order']) for row in expected['source-glossary-terms']),
        'new_publisher_metadata_excerpt_fields_separate_from_prose':sum(field['source_field_original']=='excerpt' for row in expected['source-glossary-terms'] for field in row['source_fields_original_in_order']),
        'new_unique_complete_original_author_prose_samples':len(expected['original-knowledge']),'new_original_prose_occurrences':len(expected['knowledge-occurrences']),'exact_prior_or_in_batch_prose_reuse_occurrences':reused,
        'new_exact_existing_guide_relation_occurrences':len(expected['term-existing-guide-relations']),'unique_existing_related_guide_articles':len({digest(row['existing_original_guide_article_ref']) for row in expected['term-existing-guide-relations']}),
        'new_inert_figure_source_references':len(expected['figure-source-associations']),'original_inside_figure_caption_occurrences':sum(row['source_caption_span'] is not None for row in expected['figure-source-associations']),
        'original_figure_caption_absences':sum(row['source_caption_span'] is None for row in expected['figure-source-associations']),'new_glossary_caption_literal_font_metadata_reference_links':len(expected.get('caption-font-metadata-reference-links',[])),
        'new_original_glossary_training_contexts':len(expected['term-training-contexts']),'new_derived_literal_topic_index_records':len(expected['literal-topic-index']),
        'new_complete_inert_CSS_fence_contexts':len(expected['source-code-hold-contexts']),'new_original_alt_id_metadata_contexts':len(expected['original-alt-id-metadata-contexts']),'new_inert_related_content_url_contexts':len(expected['inert-related-content-url-contexts']),
        'new_source_literal_wording_observation_contexts':len(expected['source-text-quality-observations']),'original_literal_wording_or_trailing_whitespace_occurrences':sum(len(row['original_literal_occurrences']) for row in expected['source-text-quality-observations']),
        'old_original_glossary_manifests_frozen':len(prior_glossary),'old_original_glossary_samples_frozen':prior_glossary_counts['samples'],'old_original_glossary_occurrences_frozen':prior_glossary_counts['occurrences'],'old_original_glossary_term_records_frozen':prior_glossary_counts['terms'],'old_original_glossary_figures_frozen':prior_glossary_counts['figures'],'old_glossary_caption_metadata_links_frozen':prior_glossary_counts['caption_font_links'],
        'old_original_guide_manifests_frozen':len(parents),'old_original_guide_articles_frozen':len(articles),'old_original_guide_modules_frozen':old_modules,'old_original_guide_unique_samples_frozen':1277,'old_original_guide_occurrences_frozen':old_occurrences,
        'old_original_guide_mentions_frozen':old_mentions,'old_original_direct_guide_profile_edges_frozen':old_direct,'old_historical_scoped_unresolved_guide_records_frozen':old_unresolved,'old_separate_guide_name_resolution_edges_frozen':old_edges,'old_separate_guide_context_index_deltas_frozen':old_indexes}
    counts.update(new_complete_original_quotation_convention_contexts=len(expected['original-quotation-convention-contexts']),original_language_convention_list_blocks=len(expected['original-quotation-convention-contexts']),original_language_convention_items_not_universal_rules=sum(row['source_item_count'] for row in expected['original-quotation-convention-contexts']),original_quotation_convention_lead_paragraphs_kept_with_list_not_standalone_targets=sum(int(row['original_dependent_lead_paragraph_not_standalone_target']) for row in expected['original-quotation-convention-contexts']),frozen_original_native_link_occurrences=127,frozen_historical_null_targets=72,frozen_separate_native_target_resolution_edges=72)
    assert counts==m['counts']
    preflight=p['preflight_not_yet_materialized'];assert preflight==q['preflight_not_yet_materialized']
    comparisons=[('new_original_glossary_term_metadata_records','selected_original_terms'),('new_original_literal_metadata_field_occurrences','literal_metadata_field_occurrences'),
        ('new_publisher_metadata_excerpt_fields_separate_from_prose','publisher_metadata_excerpt_fields_counted_separately'),('new_unique_complete_original_author_prose_samples','new_unique_complete_original_author_paragraphs'),
        ('new_original_prose_occurrences','original_author_paragraph_occurrences'),('new_exact_existing_guide_relation_occurrences','exact_related_lesson_occurrences'),
        ('unique_existing_related_guide_articles','unique_existing_related_guide_articles'),('new_inert_figure_source_references','new_inert_figure_source_references'),
        ('original_inside_figure_caption_occurrences','original_inside_figure_captions'),('original_figure_caption_absences','original_caption_absences'),
        ('new_glossary_caption_literal_font_metadata_reference_links','new_glossary_caption_font_metadata_reference_links'),('new_complete_inert_CSS_fence_contexts','new_complete_inert_css_fence_contexts'),
        ('new_original_alt_id_metadata_contexts','new_original_alt_id_metadata_contexts'),('new_inert_related_content_url_contexts','new_inert_related_content_url_contexts'),
        ('new_source_literal_wording_observation_contexts','new_source_literal_wording_observation_contexts'),('original_literal_wording_or_trailing_whitespace_occurrences','original_literal_wording_or_trailing_whitespace_occurrences')]
    comparisons.extend((key,key) for key in ('new_complete_original_quotation_convention_contexts', 'original_language_convention_list_blocks', 'original_language_convention_items_not_universal_rules', 'original_quotation_convention_lead_paragraphs_kept_with_list_not_standalone_targets'))
    for key,preflight_key in comparisons:assert counts[key]==preflight[preflight_key]
    assert len({row['term_id_original'] for row in expected['source-glossary-terms']})==counts['new_original_glossary_term_metadata_records']
    assert counts['new_original_glossary_training_contexts']==preflight['selected_original_terms']
    assert reused==preflight['exact_prior_or_in_batch_prose_reuse_occurrences']==len(q['exact_prior_prose_reuse_occurrences'])+len(q['exact_in_batch_prose_reuse_occurrences'])
    for proof in q['exact_in_batch_prose_reuse_occurrences']:
        a=proof['canonical_first_source'];c=[row for row in expected['knowledge-occurrences'] if (row['source_path'],row['source_file_sha256'],row['source_span'])==(a['source_body_path'],a['source_body_sha256'],a['source_span'])]
        d=[row for row in expected['knowledge-occurrences'] if (row['source_path'],row['source_file_sha256'],row['source_span'])==(proof['duplicate_source_body_path'],proof['duplicate_source_body_sha256'],proof['duplicate_source_span'])]
        assert len(c)==len(d)==1 and c[0]['sample_id']!=d[0]['sample_id'] and c[0]['original_knowledge_ref']==d[0]['original_knowledge_ref']
        rr=c[0]['original_knowledge_ref'];assert rr['source_manifest']==mf and proof['exact_text_sha256'] not in known
        assert resolve(rr)['exact_text_sha256']==proof['exact_text_sha256']
    for proof in q['exact_prior_prose_reuse_occurrences']:
        occ=[row for row in expected['knowledge-occurrences'] if (row['source_path'],row['source_span'])==(proof['source_path'],proof['source_span'])]
        assert len(occ)==1 and occ[0]['original_knowledge_ref']==proof['existing_original_knowledge_ref']

    assert sum(file.stat().st_size for file in output.iterdir())<=p['maximum_new_payload_bytes']==524288 and p['minimum_free_bytes']==6442450944 and p['pending_archive_limit_bytes']==8589934592
    assert m['source_text_cache_members_reused_for_build']==len(sources) and m['source_text_cache_bytes_reused_for_build']==p['source_text_bytes_already_collected_and_verified']
    assert all(m[key]==0 for key in ['new_source_download_bytes','new_native_font_or_image_originals','new_font_profiles_or_original_guide_articles_or_modules','new_author_pairing_examples_or_human_preference_votes','new_independent_source_repositories_or_datasets'])
    assert m['raw_material_counters_advanced'] is m['old_records_rewritten_or_regenerated'] is False and m['model_training']=='not_performed'
    return {'state':'complete_independent_original_numeral_punctuation_language_conventions_and_plural_caption_audit_passed','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),'counts':counts,
        'all_fixed_original_text_sizes_git_blobs_sha256_explicit_original_folder_grant_and_candidate_tree_sources_verified':True,
        'all_rows_original_C_string_metadata_order_paragraphs_figures_captions_gaps_lesson_edges_font_label_and_record_refs_independently_reconstructed':True,
        'all_original_complete_paragraphs_deduped_against_frozen_guide_and_ordered_glossary_parents_with_excerpts_captions_code_counted_separately':True,
        'all_26_guide_parents_85_articles_ten_modules_1283_occurrences_ordered_glossary_parent_prefix_and_font_reference_histories_scripts_outputs_refinement_tree_and_plan_hashes_frozen':True,
        'independent_source_parser':'Token/CUnescape metadata, line-delimited paragraph ranges and independent figure/caption/gap expressions; no producer or glossary/guide parser import, source execution, network or native asset request.',
        'all_qualified_original_metadata_inert_reference_wording_and_optional_complete_CSS_contexts_independently_reconstructed':True,
        'exact_SHA_only_in_batch_canonical_paragraph_reuse_keeps_all_source_occurrences_and_near_duplicates_distinct':True,
        'complete_original_style_guide_condition_three_language_items_and_non_universal_scope_independently_reconstructed':True,
        'all_127_original_native_links_72_historical_nulls_and_72_prior_resolution_overlays_outputs_and_script_hashes_frozen':True,
        'native_assets_preference_votes_individual_authors_or_model_weights_inferred':False,
        'validator_sha256':sha(Path(__file__).read_bytes()),'validator_source_helper_sha256':sha((ROOT/'scripts/validate_google_fonts_glossary_quotation_conventions_source.py').read_bytes()),'validator_shared_source_helper_sha256':sha((ROOT/'scripts/validate_google_fonts_glossary_increment_source.py').read_bytes())}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output)
        if args.report:
            raw=(json.dumps(result,indent=2)+'\n').encode()
            if args.report.exists():assert args.report.read_bytes()==raw
            else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
        print(json.dumps(result))
