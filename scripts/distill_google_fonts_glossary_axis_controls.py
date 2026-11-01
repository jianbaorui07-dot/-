#!/usr/bin/env python3
"""Trace original glossary paragraphs, metadata, old-guide relations and inert figure context."""
import argparse
import collections
import fcntl
import json
from pathlib import Path
import re
import shutil
import tempfile

from build_google_fonts_source_profile_links import checked
from collect_source_font_metadata import checked as checked_source
from distill_google_fonts_knowledge_increment import checked_manifest,knowledge_chain
from distill_govuk_guidance import topics
from distill_rico_annotation_metadata import digest,encode,sha
from distill_uswds_type_spacing import span
from google_fonts_glossary_increment_source import asset_path,caption_font_anchor,term_metadata,whitespace_gaps,checked_wording_observation
from google_fonts_glossary_axis_controls_source import checked_body_parts,API_SCOPE,CSS_SCOPE,COMMENT_SCOPE,PAIR_SCOPE,API_LEAD
from google_fonts_knowledge_source import figure_text,source_ref
from google_fonts_glossary_ancestry import verified_glossary_parents

from google_fonts_glossary_axis_caption_source import caption_anchors
from google_fonts_glossary_axis_caption_targets import caption_targets

ROOT=Path(__file__).resolve().parents[1]
REPO='google/fonts';REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
PREFIX='cc-by-sa/knowledge/glossary/terms/'
SCRIPTS=['distill_google_fonts_glossary_axis_controls.py','google_fonts_glossary_axis_controls_source.py','google_fonts_glossary_ancestry.py','google_fonts_glossary_increment_source.py','google_fonts_glossary_source.py','google_fonts_knowledge_source.py',
    'distill_google_fonts_knowledge_increment.py','build_google_fonts_source_profile_links.py','collect_source_font_metadata.py',
    'collect_google_fonts_glossary_sources.py','distill_govuk_guidance.py','distill_rico_annotation_metadata.py',
    'distill_uswds_type_spacing.py','prepare_distillation.py','google_fonts_glossary_axis_caption_source.py','google_fonts_glossary_axis_caption_targets.py']


def frozen_native_history(plan, qualification):
    base = plan['frozen_native_link_association_manifest']
    base_hash = plan['frozen_native_link_association_manifest_sha256']
    history = plan['frozen_native_target_resolution_manifests']
    assert (base, base_hash, history) == (qualification['frozen_native_link_association_manifest'], qualification['frozen_native_link_association_manifest_sha256'], qualification['frozen_native_target_resolution_manifests'])
    assert list(history) == [f'catalog/distilled/google-fonts-knowledge/glossary-native-target-resolutions-{i:03d}/manifest.json' for i in range(1, 11)]
    manifests = {base: base_hash, **history}; groups = {}; seen = {}
    for path, value in manifests.items():
        old, parts = checked_manifest(ROOT/path, value); groups[path] = parts
        assert (old['source_repo'], old['source_revision'], old['license']) == (REPO, REV, 'CC-BY-SA-4.0')
        assert old['raw_material_counters_advanced'] is False and old['model_training'] == 'not_performed'
        assert sha((ROOT/old['plan']).read_bytes()) == old['input_fingerprint']['plan_sha256']
        old_plan = json.loads((ROOT/old['plan']).read_bytes())
        assert sha((ROOT/old_plan['source_scope_qualification']).read_bytes()) == old_plan['source_scope_qualification_sha256'] == old['input_fingerprint']['source_scope_qualification_sha256']
        if path != base:
            assert old['historical_null_target_records_or_indexes_rewritten'] is False
            assert old['input_fingerprint']['frozen_base_native_link_manifest_sha256'] == base_hash
            assert old['input_fingerprint'].get('prior_native_target_resolution_manifests', {}) == seen
            seen[path] = value
        else:
            assert old['old_records_rewritten_or_regenerated'] is False
    links = groups[base]['source-native-link-occurrences.jsonl']
    assert len(links) == 127 and sum(row['target_existing_glossary_term_ref'] is None for row in links) == 72
    assert sum(len(groups[path]['native-target-resolution-overlays.jsonl']) for path in history) == 72
    return {'frozen_native_link_association_manifest_sha256': base_hash, 'frozen_native_target_resolution_manifests': history}



def original_strings(value):
    if isinstance(value,str):yield value
    elif isinstance(value,dict):
        for child in value.values():yield from original_strings(child)
    elif isinstance(value,list):
        for child in value:yield from original_strings(child)



def build(plan_path,output):
    plan_path=plan_path.resolve();output=output.resolve();plan_relative=str(plan_path.relative_to(ROOT));p=json.loads(plan_path.read_bytes())
    assert (p['source_repo'],p['source_revision'],p['maximum_new_download_bytes'])==(REPO,REV,0)
    assert output==ROOT/p['output'] and re.fullmatch(r'catalog/distilled/google-fonts-knowledge/glossary-original-[0-9]{3}',p['output'])
    assert (p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(524288,6442450944,8589934592)
    qp=ROOT/p['source_scope_qualification'];assert sha(qp.read_bytes())==p['source_scope_qualification_sha256'];q=json.loads(qp.read_bytes())
    assert (q['repo'],q['revision'],q['data_license'])==(REPO,REV,'CC-BY-SA-4.0') and isinstance(q['source_scope_holds_and_exclusions'],list)
    root_path=q['existing_original_content_qualification'];assert sha((ROOT/root_path).read_bytes())==q['existing_original_content_qualification_sha256'];root=json.loads((ROOT/root_path).read_bytes());root_cache=ROOT/root['cache']
    assert root['data_license']=='CC-BY-SA-4.0' and root['revision']==REV
    grant_receipts={}
    for path in ('cc-by-sa/README.md','cc-by-sa/LICENSE.txt','cc-by-sa/knowledge/README.md','cc-by-sa/knowledge/contributors.textproto'):
        receipt=root['verified_files'][path];raw=(root_cache/receipt['git_blob_sha']).read_bytes();checked_source(raw,receipt);grant_receipts[path]=receipt['sha256']
    grant=(root_cache/root['verified_files']['cc-by-sa/README.md']['git_blob_sha']).read_bytes().decode()
    assert 'Everything within this folder structure is covered by that license.' in grant and 'Attribution ShareAlike 4.0' in grant
    assert sha((ROOT/p['candidate_inventory']).read_bytes())==p['candidate_inventory_sha256']==q['candidate_inventory_sha256'];inventory=json.loads((ROOT/p['candidate_inventory']).read_bytes())
    assert (inventory['repo'],inventory['revision'],inventory['observed_term_directory_candidates'])==(REPO,REV,185)
    cache=ROOT/p['cache'];sources=json.loads((cache/'source-files.json').read_bytes());assert sources==p['sources']==q['verified_files'];texts={}
    for path,receipt in sources.items():
        assert path.startswith(PREFIX) and Path(path).name in ('content.md','term.textproto') and (receipt['repo'],receipt['revision'])==(REPO,REV)
        raw=(cache/receipt['git_blob_sha']).read_bytes();checked_source(raw,receipt);texts[path]=raw.decode()
    assert len(sources)==q['source_text_member_count']==2*len(p['selected_terms_in_original_review_order']) and 0<len(sources)<=16
    assert sum(receipt['bytes'] for receipt in sources.values())==p['source_text_bytes_already_collected_and_verified']==q['source_text_bytes']<=65536
    assert all(0<receipt['bytes']<=16384 for receipt in sources.values())
    assert sha((ROOT/q['collector']).read_bytes())==q['collector_sha256'] and sha((ROOT/q['collector_verified_cache_helper']).read_bytes())==q['collector_verified_cache_helper_sha256']
    for path,receipt in q['candidate_term_tree_metadata_receipts'].items():
        raw=(ROOT/path).read_bytes();assert (len(raw),sha(raw))==(receipt['bytes'],receipt['sha256'])
    guide_parents=knowledge_chain(ROOT/p['parent_original_guide_knowledge_manifest'],p['parent_original_guide_knowledge_manifest_sha256'])
    guide_hashes={path:sha((ROOT/path).read_bytes()) for path,_,_ in guide_parents};assert guide_hashes==p['all_frozen_original_guide_knowledge_manifests'] and len(guide_parents)==26
    known={};articles=collections.defaultdict(list);old_guide_occurrences=old_modules=0
    for path,manifest,parts in guide_parents:
        old_guide_occurrences+=len(parts.get('knowledge-occurrences.jsonl',[]));old_modules+=len(parts.get('source-modules.jsonl',[]))
        for row in parts.get('original-knowledge.jsonl',[]):
            h=row['exact_text_sha256'];assert sha(row['decoded_source_text_original'].encode())==h and h not in known;known[h]=source_ref(path,'original-knowledge.jsonl',row)
        for row in parts.get('source-articles.jsonl',[]):articles[row['lesson_id_original']].append((path,row))
        if 'source_boundary_refinement' in manifest:assert sha((ROOT/manifest['source_boundary_refinement']).read_bytes())==manifest['input_fingerprint']['source_boundary_refinement_sha256']
    assert (len(known),old_guide_occurrences,len(articles),old_modules)==(1277,1283,85,10)
    prior_glossary=p['prior_original_glossary_manifests']
    prior_glossary_counts,prior_term_ids=verified_glossary_parents(p,q,guide_hashes,known)
    pc=p['expected_prior_original_counts'];assert (len(known),len(prior_glossary),prior_glossary_counts['samples'],prior_glossary_counts['occurrences'],prior_glossary_counts['terms'])==(pc['guide_and_glossary_unique_samples'],pc['glossary_manifests'],pc['samples'],pc['occurrences'],pc['terms'])
    assert len(prior_glossary)==int(output.name.rsplit('-',1)[1])-1
    assert not q['source_scope_holds_and_exclusions'] and len(q['source_axis_control_contexts'])==p['preflight_not_yet_materialized']['new_complete_axis_control_context_occurrences']
    native_history_fp=frozen_native_history(p,q)
    resolution_hashes=p['old_source_profile_resolution_manifests'];old_edges=old_indexes=0
    for path,h in resolution_hashes.items():
        old,parts=checked(ROOT/path,h);assert (old['source_repo'],old['source_revision'])==(REPO,REV) and old['old_artifacts_rewritten'] is False and old['model_training']=='not_performed'
        old_edges+=len(parts['original-unresolved-profile-resolution-overlays.jsonl']);old_indexes+=len(parts['original-context-resolution-index-deltas.jsonl'])
        if 'derived_payload_boundary_refinement' in old:assert sha((ROOT/old['derived_payload_boundary_refinement']).read_bytes())==old['input_fingerprint']['current_derived_payload_boundary_refinement_sha256']
        for boundary,h in old['input_fingerprint'].get('frozen_prior_payload_boundary_refinements',{}).items():assert sha((ROOT/boundary).read_bytes())==h
    assert (len(resolution_hashes),old_edges,old_indexes)==(9,34,31)
    assert resolution_hashes[p['frozen_current_source_profile_resolution_manifest']]==p['frozen_current_source_profile_resolution_manifest_sha256']
    old_mentions=old_direct=old_unresolved=0
    for path,h in p['old_original_guide_mention_reference_overlays'].items():
        old,parts=checked_manifest(ROOT/path,h);old_mentions+=len(parts['source-font-mentions.jsonl']);old_direct+=len(parts['mention-profile-reference-links.jsonl']);old_unresolved+=len(parts['scope-unresolved-font-mentions.jsonl'])
    assert (old_mentions,old_direct,old_unresolved)==(105,67,38)
    font_path=p['frozen_caption_font_profile_manifest'];font_m,font_g=checked(ROOT/font_path,p['frozen_caption_font_profile_manifest_sha256']);font_candidates=[]
    for row in font_g['family-profiles.jsonl']:
        rr=source_ref(font_path,'family-profiles.jsonl',row,'profile_id')
        if rr==p['literal_caption_font_profile_reference']:font_candidates.append((row,rr))
    assert len(font_candidates)==1;font,font_ref=font_candidates[0]
    assert font['name']=='Source Serif 4' and font['metadata_reference']['revision']==REV and font['native_font_availability_rechecked'] is font['native_variant_or_visual_verification_performed'] is False
    caption_manifests={font_path:p['frozen_caption_font_profile_manifest_sha256']}
    assert p['caption_metadata_targets']==q['caption_metadata_targets'] and p['frozen_accepted_source_only_manifests']==q['frozen_accepted_source_only_manifests']
    font_targets,target_fp,target_manifests=caption_targets(p['caption_metadata_targets'],p['frozen_accepted_source_only_manifests'])
    caption_manifests.update(target_manifests)
    api_registry={}
    for path,value in {**guide_hashes,**prior_glossary}.items():
        old,parts=checked_manifest(ROOT/path,value);old_fp=old['input_fingerprint']
        caption_manifests.update(old_fp.get('prior_caption_font_metadata_manifests',{}))
        if 'accepted_caption_font_profile_manifest_sha256' in old_fp:
            caption_manifests[old_fp['accepted_caption_font_profile_ref']['source_manifest']]=old_fp['accepted_caption_font_profile_manifest_sha256']
    for path,value in caption_manifests.items():checked(ROOT/path,value)
    for path,value in prior_glossary.items():
        _,parts=checked_manifest(ROOT/path,value)
        for file,rows in parts.items():
            for row in rows:
                if row.get('source_lead_original')==API_LEAD and row.get('source_data_cell_count')==4:
                    key=sha(row['original_source_markup'].encode());api_registry.setdefault(key,source_ref(path,file,row))
    fp={'plan_sha256':sha(plan_path.read_bytes()),'source_scope_qualification_sha256':p['source_scope_qualification_sha256'],
        'root_original_content_qualification_sha256':q['existing_original_content_qualification_sha256'],'grant_registry_original_source_sha256':grant_receipts,
        'candidate_inventory_sha256':p['candidate_inventory_sha256'],'candidate_tree_metadata_receipts':q['candidate_term_tree_metadata_receipts'],
        'source_original_sha256':{path:receipt['sha256'] for path,receipt in sources.items()},'all_frozen_original_guide_knowledge_manifests':guide_hashes,
        'prior_original_glossary_manifests':prior_glossary,'old_source_profile_resolution_manifests':resolution_hashes,
        'old_original_guide_mention_reference_overlays':p['old_original_guide_mention_reference_overlays'],
        'frozen_caption_font_profile_manifest_sha256':p['frozen_caption_font_profile_manifest_sha256'],
        'prior_caption_font_metadata_manifests':caption_manifests,'prior_API_context_markup_registry':dict(api_registry),'current_caption_metadata_targets':target_fp,'frozen_accepted_source_only_manifests':p['frozen_accepted_source_only_manifests'],
        **native_history_fp,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS+[Path(q['collector']).name]}}
    if output.exists():
        old,parts=checked_manifest(output/'manifest.json',sha((output/'manifest.json').read_bytes()))
        assert old['input_fingerprint']==fp and {file.name for file in output.iterdir()}=={'manifest.json'}|{entry['path'] for entry in old['outputs']}
        print(json.dumps({'state':'unchanged_after_original_source_grant_parent_script_reference_and_output_sha_verification','counts':old['counts']}));return
    mf=str((output/'manifest.json').relative_to(ROOT));groups=collections.defaultdict(list)
    def add(file,row):
        assert all(existing['sample_id']!=row['sample_id'] for existing in groups[file]);groups[file].append(row);return source_ref(mf,file+'.jsonl',row)
    def provenance(path):
        source=sources[path];return {'source_repo':REPO,'source_revision':REV,'source_path':path,'source_git_blob_sha':source['git_blob_sha'],'source_file_sha256':source['sha256']}
    refs=dict(known);reused=0
    for selection in p['selected_terms_in_original_review_order']:
        term_id=selection['term_id_original'];body_path=selection['body_path'];metadata_path=selection['metadata_path']
        assert body_path==PREFIX+term_id+'/content.md' and metadata_path==PREFIX+term_id+'/term.textproto'
        assert (REPO,REV,term_id) not in prior_term_ids
        tree=json.loads((cache/(term_id+'-tree.json')).read_bytes());assert tree['sha']==selection['source_term_tree_sha'] and tree['truncated'] is False
        for member in (body_path,metadata_path):
            item=next(item for item in tree['tree'] if item['path']==Path(member).name)
            assert (item['type'],item['sha'],item['size'])==('blob',sources[member]['git_blob_sha'],sources[member]['bytes'])
        assert sum(row['term_id_original']==term_id and row['git_tree_sha']==selection['source_term_tree_sha'] for row in inventory['candidate_rows'])==1
        text=texts[body_path];fields=term_metadata(texts[metadata_path]);name=next(field['decoded_value_original'] for field in fields if field['source_field_original']=='name');assert name==selection['source_term_name_original']
        term={'sample_id':'gf-glossary-original-term-'+digest([REPO,REV,metadata_path,sources[metadata_path]['sha256']])[:24],**provenance(metadata_path),
            'term_id_original':term_id,'source_term_name_original':name,'source_fields_original_in_order':fields,'source_body_path':body_path,'source_body_sha256':sources[body_path]['sha256'],
            'per_term_author_fields_present':False,'per_term_author_or_global_contributor_link_inferred':False,'original_metadata_excerpt_is_separate_from_complete_body_paragraphs':True,
            'official_train_test_split_original':None,'source_values_or_field_order_rewritten':False,'license':'CC-BY-SA-4.0'}
        tr=add('source-glossary-terms',term);ordered=[];spans=[];metadata_context_refs=[];quality_refs=[]
        for position,field in enumerate(fields):
            if field['source_field_original']=='related_lessons':
                lesson=field['decoded_value_original'];assert len(articles[lesson])==1;path,article=articles[lesson][0];ar=source_ref(path,'source-articles.jsonl',article)
                add('term-existing-guide-relations',{'sample_id':'gf-glossary-original-related-guide-'+digest([tr,position,field,ar])[:24],'source_glossary_term_ref':tr,
                    'source_metadata_field_position':position,'source_original_related_lesson_field':field,'related_lesson_id_original':lesson,'existing_original_guide_article_ref':ar,
                    'existing_guide_article_rewritten_or_new_guide_inferred':False,'native_lesson_id_normalized_or_relationship_invented':False})
            if field['source_field_original']=='alt_ids':
                metadata_context_refs.append(add('original-alt-id-metadata-contexts',{'sample_id':'gf-glossary-original-alt-id-metadata-'+digest([tr,position,field])[:24],
                    'source_glossary_term_ref':tr,'source_metadata_field_position':position,'source_original_alt_id_field':field,
                    'association_type':'publisher_declared_alternate_native_term_id_metadata_only',
                    'semantic_term_merge_profile_alias_or_navigation_action_inferred':False,'source_alt_id_promoted_to_crawler_next_work':False}))
            if field['source_field_original']=='related_content_urls':
                metadata_context_refs.append(add('inert-related-content-url-contexts',{'sample_id':'gf-glossary-original-inert-content-URL-'+digest([tr,position,field])[:24],
                    'source_glossary_term_ref':tr,'source_metadata_field_position':position,'source_original_related_content_url_field':field,
                    'external_content_downloaded_embedded_or_executed':False,'outside_video_license_native_availability_duration_or_preference_inferred':False}))
        contexts=[row for row in q['source_axis_control_contexts'] if row['source_path']==body_path]
        prose,headings,figures,resources=checked_body_parts(text,contexts,term_id);assert not headings and not resources
        for context in contexts:
            assert context['source_file_sha256']==sources[body_path]['sha256'] and context['term_id_original']==term_id
            key=sha(context['original_source_markup'].encode());is_api=context['scope']==API_SCOPE
            reuse=api_registry.get(key) if is_api else None
            rr=add('original-axis-control-contexts',{'sample_id':'gf-glossary-axis-control-context-'+digest([tr,context,reuse])[:24],**provenance(body_path),
                'source_glossary_term_ref':tr,**context,'license':'CC-BY-SA-4.0','exact_context_markup_sha256':key,
                'exact_prior_or_in_batch_API_context_markup_ref':reuse,'API_text_reuse_scope':'exact_complete_markup_only_all_native_term_body_span_and_axis_relations_remain_separate',
                'different_native_axes_or_parameter_semantics_merged':False,
                'source_context_promoted_to_standalone_paragraph_or_preference_vote':False,'source_family_or_variant_link_inferred_from_example':False})
            if is_api and reuse is None:api_registry[key]=rr
            position=context.get('source_training_block_span',context['source_span']);ordered.append((position['unicode_start'],{'source_block_kind':context['scope'],'source_record_ref':rr}));spans.append(position)
        for specification in q['source_text_quality_observations']:
            if specification['source_path']!=body_path:continue
            assert specification['source_file_sha256']==sources[body_path]['sha256'];checked_wording_observation(text,specification)
            quality_refs.append(add('source-text-quality-observations',{'sample_id':'gf-glossary-original-literal-wording-'+digest([tr,specification])[:24],
                'source_glossary_term_ref':tr,**specification,'scope':'original_source_literal_wording_and_whitespace_only'}))
        for block in prose:
            original=block['decoded_source_text_original'];h=sha(original.encode());kr=refs.get(h)
            if kr is None:
                kr=add('original-knowledge',{'sample_id':'gf-glossary-original-knowledge-'+digest([REPO,REV,h])[:24],'decoded_source_text_original':original,'exact_text_sha256':h,
                    'license':'CC-BY-SA-4.0','original_text_rewritten':False,'source_instructions_executed':False,'universal_aesthetic_or_independently_measured_truth':False});refs[h]=kr
            else:reused+=1
            position=block['source_span'];rr=add('knowledge-occurrences',{'sample_id':'gf-glossary-original-occurrence-'+digest([body_path,sources[body_path]['sha256'],position])[:24],
                **provenance(body_path),'source_glossary_term_ref':tr,'source_span':position,'original_knowledge_ref':kr,
                'attribution_scope':'original_Google_Fonts_Knowledge_folder_no_term_author_field_provided','source_qualifications_rewritten_or_generalized':False})
            ordered.append((position['unicode_start'],{'source_block_kind':'complete_original_author_prose','source_record_ref':rr}));spans.append(position)
        for match in figures:
            original=figure_text(text,match);position=original['source_figure_span'];row={'sample_id':'gf-glossary-original-figure-reference-'+digest([REPO,REV,body_path,original])[:24],
                **provenance(body_path),'source_glossary_term_ref':tr,**original,'source_asset_path_in_repository':asset_path(body_path,original['image_path_original']),
                'native_image_asset_bytes_available_or_checksum_verified':False,'source_alt_caption_independently_visually_verified':False,
                'source_asset_or_markup_executed':False,'native_font_permission_or_independent_design_inferred':False}
            fr=add('figure-source-associations',row);ordered.append((position['unicode_start'],{'source_block_kind':'inert_source_figure_alt_and_caption','source_record_ref':fr}));spans.append(position)
            for anchor in caption_anchors(original['source_caption_text_original']):
                base=original['source_caption_span']['unicode_start'];name=anchor['name_original']
                ar=add('caption-source-anchor-contexts',{'sample_id':'gf-axis-original-caption-anchor-'+digest([fr,anchor])[:24],**provenance(body_path),
                    'source_glossary_term_ref':tr,'source_figure_ref':fr,'source_anchor_ordinal':anchor['source_anchor_ordinal'],
                    'source_anchor_original_markup':anchor['source_anchor_original_markup'],'source_anchor_span':span(text,base+anchor['anchor_start'],base+anchor['anchor_end']),
                    'source_caption_prefix_original':anchor['source_caption_prefix_original'],'source_visible_font_name_original':name,
                    'source_visible_font_name_span':span(text,base+anchor['name_start'],base+anchor['name_end']),
                    'source_URL_original':anchor['source_URL_original'],'source_URL_span':span(text,base+anchor['URL_start'],base+anchor['URL_end']),
                    'source_markup_URL_or_namecase_normalized_or_executed':False})
                if name in font_targets:
                    profile,target,review=font_targets[name];assert profile['name']==name
                    add('caption-font-metadata-reference-links',{'sample_id':'gf-axis-original-caption-metadata-ref-'+digest([ar,target])[:24],
                        'source_glossary_term_ref':tr,'source_figure_ref':fr,'source_caption_anchor_ref':ar,
                        'source_visible_font_name_original':name,'source_url_original':anchor['source_URL_original'],
                        'source_only_font_metadata_ref':target,'metadata_target_review_state_before_current_PR':review,
                        'association_type':'literal_visible_source_caption_name_to_same_revision_metadata_only_without_axis_or_visual_equivalence',
                        'URL_decoded_or_fuzzy_or_casefolded_alias_inferred':False,'current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified':False,
                        'caption_promoted_to_native_permission_preference_or_axis_parameter_equivalence':False,'old_original_guide_mentions_or_resolution_edges_rewritten':False})
                else:
                    holds=[h for h in q['source_literal_caption_name_holds'] if h['source_path']==body_path and h['source_figure_span']==original['source_figure_span'] and h['name_original']==name and h['URL_original']==anchor['source_URL_original']];assert len(holds)==1
                    add('caption-literal-name-holds',{'sample_id':'gf-axis-original-caption-name-hold-'+digest([ar,holds[0]])[:24],
                        'source_glossary_term_ref':tr,'source_figure_ref':fr,'source_caption_anchor_ref':ar,'source_visible_font_name_original':name,
                        'source_url_original':anchor['source_URL_original'],'source_literal_name_target_hold':holds[0],
                        'native_family_project_URL_or_fuzzy_alias_inferred':False,'native_asset_rights_or_current_availability_inferred':False})
        add('term-training-contexts',{'sample_id':'gf-glossary-original-training-context-'+digest(tr)[:24],'source_glossary_term_ref':tr,
            'source_block_refs_in_original_order':[value for _,value in sorted(ordered,key=lambda item:item[0])],
            'original_whitespace_gap_contexts':whitespace_gaps(text,spans),'source_additional_metadata_context_refs':metadata_context_refs,'source_text_quality_observation_refs':quality_refs,'source_quote_or_editorial_gaps_are_explicit':True,
            'raw_article_file_copied_or_source_text_rewritten':False,'native_image_training_readiness_or_human_preference_vote_inferred':False})
    for row in groups['original-knowledge']:
        for topic,label,pattern in topics():
            matches=[{'unicode_start':match.start(),'unicode_end':match.end(),'exact_match_original':match.group()} for match in re.finditer(pattern,row['decoded_source_text_original'],re.I)]
            if matches:add('literal-topic-index',{'sample_id':'gf-glossary-original-literal-topic-'+digest([row['sample_id'],topic,matches])[:24],
                'original_knowledge_ref':source_ref(mf,'original-knowledge.jsonl',row),'topic':topic,'label':label,'rule_regex':pattern,'literal_source_matches':matches,
                'independently_verified_semantics_palette_WCAG_or_preference_inferred':False})
    counts={'new_original_glossary_term_metadata_records':len(groups['source-glossary-terms']),'new_original_literal_metadata_field_occurrences':sum(len(row['source_fields_original_in_order']) for row in groups['source-glossary-terms']),
        'new_publisher_metadata_excerpt_fields_separate_from_prose':sum(field['source_field_original']=='excerpt' for row in groups['source-glossary-terms'] for field in row['source_fields_original_in_order']),
        'new_unique_complete_original_author_prose_samples':len(groups['original-knowledge']),'new_original_prose_occurrences':len(groups['knowledge-occurrences']),'exact_prior_or_in_batch_prose_reuse_occurrences':reused,
        'new_exact_existing_guide_relation_occurrences':len(groups['term-existing-guide-relations']),'unique_existing_related_guide_articles':len({digest(row['existing_original_guide_article_ref']) for row in groups['term-existing-guide-relations']}),
        'new_inert_figure_source_references':len(groups['figure-source-associations']),'original_inside_figure_caption_occurrences':sum(row['source_caption_span'] is not None for row in groups['figure-source-associations']),
        'original_figure_caption_absences':sum(row['source_caption_span'] is None for row in groups['figure-source-associations']),
        'new_glossary_caption_literal_font_metadata_reference_links':len(groups.get('caption-font-metadata-reference-links',[])),'new_original_glossary_training_contexts':len(groups['term-training-contexts']),
        'new_complete_inert_CSS_fence_contexts':len(groups['source-code-hold-contexts']),'new_original_alt_id_metadata_contexts':len(groups['original-alt-id-metadata-contexts']),'new_inert_related_content_url_contexts':len(groups['inert-related-content-url-contexts']),
        'new_source_literal_wording_observation_contexts':len(groups['source-text-quality-observations']),'original_literal_wording_or_trailing_whitespace_occurrences':sum(len(row['original_literal_occurrences']) for row in groups['source-text-quality-observations']),
        'old_original_glossary_manifests_frozen':len(prior_glossary),'old_original_glossary_samples_frozen':prior_glossary_counts['samples'],'old_original_glossary_occurrences_frozen':prior_glossary_counts['occurrences'],'old_original_glossary_term_records_frozen':prior_glossary_counts['terms'],'old_original_glossary_figures_frozen':prior_glossary_counts['figures'],'old_glossary_caption_metadata_links_frozen':prior_glossary_counts['caption_font_links'],
        'new_derived_literal_topic_index_records':len(groups['literal-topic-index']),'old_original_guide_manifests_frozen':26,'old_original_guide_articles_frozen':85,'old_original_guide_modules_frozen':10,
        'old_original_guide_unique_samples_frozen':1277,'old_original_guide_occurrences_frozen':1283,'old_original_guide_mentions_frozen':105,'old_original_direct_guide_profile_edges_frozen':67,
        'old_historical_scoped_unresolved_guide_records_frozen':38,'old_separate_guide_name_resolution_edges_frozen':34,'old_separate_guide_context_index_deltas_frozen':31}
    contexts_out=groups['original-axis-control-contexts'];api=[r for r in contexts_out if r['scope']==API_SCOPE];css=[r for r in contexts_out if r['scope']==CSS_SCOPE];counts.update(new_complete_axis_control_context_occurrences=len(contexts_out),new_complete_original_API_lead_table_occurrences=len(api),new_unique_complete_API_lead_table_markup_strings=sum(r['exact_prior_or_in_batch_API_context_markup_ref'] is None for r in api),exact_prior_or_in_batch_API_context_markup_reuse_occurrences=sum(r['exact_prior_or_in_batch_API_context_markup_ref'] is not None for r in api),new_complete_original_CSS_lead_fence_occurrences=len(css),new_inert_original_editorial_comment_contexts=sum(r['scope']==COMMENT_SCOPE for r in contexts_out),new_complete_figure_implementation_lead_contexts=sum(r['scope']==PAIR_SCOPE for r in contexts_out),new_original_API_parameter_data_cell_occurrences=sum(r['source_data_cell_count'] for r in api),new_inert_original_caption_name_holds=len(groups['caption-literal-name-holds']),new_original_literal_caption_anchor_occurrences=len(groups['caption-source-anchor-contexts']),frozen_original_native_link_occurrences=127,frozen_historical_null_targets=72,frozen_separate_native_target_resolution_edges=72);counts['new_complete_inert_CSS_fence_contexts']=len(css)+len(groups['source-code-hold-contexts'])
    expected=p['preflight_not_yet_materialized']
    mapping={'new_original_glossary_term_metadata_records':'selected_original_terms','new_original_literal_metadata_field_occurrences':'literal_metadata_field_occurrences',
        'new_publisher_metadata_excerpt_fields_separate_from_prose':'publisher_metadata_excerpt_fields_counted_separately','new_unique_complete_original_author_prose_samples':'new_unique_complete_original_author_paragraphs',
        'new_original_prose_occurrences':'original_author_paragraph_occurrences','new_exact_existing_guide_relation_occurrences':'exact_related_lesson_occurrences',
        'unique_existing_related_guide_articles':'unique_existing_related_guide_articles','new_inert_figure_source_references':'new_inert_figure_source_references',
        'original_inside_figure_caption_occurrences':'original_inside_figure_captions','original_figure_caption_absences':'original_caption_absences',
        'new_glossary_caption_literal_font_metadata_reference_links':'new_glossary_caption_font_metadata_reference_links','new_complete_inert_CSS_fence_contexts':'new_complete_inert_css_fence_contexts',
        'new_original_alt_id_metadata_contexts':'new_original_alt_id_metadata_contexts','new_inert_related_content_url_contexts':'new_inert_related_content_url_contexts',
        'new_source_literal_wording_observation_contexts':'new_source_literal_wording_observation_contexts','original_literal_wording_or_trailing_whitespace_occurrences':'original_literal_wording_or_trailing_whitespace_occurrences'}
    for key in ('new_complete_axis_control_context_occurrences','new_complete_original_API_lead_table_occurrences','new_unique_complete_API_lead_table_markup_strings','exact_prior_or_in_batch_API_context_markup_reuse_occurrences','new_complete_original_CSS_lead_fence_occurrences','new_inert_original_editorial_comment_contexts','new_complete_figure_implementation_lead_contexts','new_original_API_parameter_data_cell_occurrences','new_inert_original_caption_name_holds','new_original_literal_caption_anchor_occurrences'):mapping[key]=key
    assert all(counts[key]==expected[value] for key,value in mapping.items())
    assert len({row['term_id_original'] for row in groups['source-glossary-terms']})==counts['new_original_glossary_term_metadata_records']
    assert counts['new_original_glossary_training_contexts']==expected['selected_original_terms']
    assert reused==expected['exact_prior_or_in_batch_prose_reuse_occurrences']==len(q['exact_prior_prose_reuse_occurrences'])+len(q['exact_in_batch_prose_reuse_occurrences'])
    for proof in q['exact_in_batch_prose_reuse_occurrences']:
        first=proof['canonical_first_source']
        canonical=[row for row in groups['knowledge-occurrences'] if row['source_path']==first['source_body_path'] and row['source_file_sha256']==first['source_body_sha256'] and row['source_span']==first['source_span']]
        duplicate=[row for row in groups['knowledge-occurrences'] if row['source_path']==proof['duplicate_source_body_path'] and row['source_file_sha256']==proof['duplicate_source_body_sha256'] and row['source_span']==proof['duplicate_source_span']]
        assert len(canonical)==len(duplicate)==1 and canonical[0]['sample_id']!=duplicate[0]['sample_id']
        assert canonical[0]['original_knowledge_ref']==duplicate[0]['original_knowledge_ref']==refs[proof['exact_text_sha256']]
        assert refs[proof['exact_text_sha256']]['source_manifest']==mf and proof['exact_text_sha256'] not in known
        row=next(row for row in groups['original-knowledge'] if row['sample_id']==refs[proof['exact_text_sha256']]['record_id'])
        assert row['exact_text_sha256']==proof['exact_text_sha256'] and digest(row)==refs[proof['exact_text_sha256']]['record_sha256']
    for proof in q['exact_prior_prose_reuse_occurrences']:
        matches=[row for row in groups['knowledge-occurrences'] if row['source_path']==proof['source_path'] and row['source_span']==proof['source_span']]
        assert len(matches)==1 and matches[0]['original_knowledge_ref']==proof['existing_original_knowledge_ref']

    files={name+'.jsonl':''.join(encode(row)+'\n' for row in rows).encode() for name,rows in groups.items() if rows}
    manifest={'state':'original_axis_control_paragraphs_complete_API_CSS_comment_figure_contexts_and_literal_metadata_references_prepared','source_repo':REPO,'source_revision':REV,'license':'CC-BY-SA-4.0','plan':plan_relative,
        'input_fingerprint':fp,'counts':counts,'source_scope_qualification':p['source_scope_qualification'],'attribution':'Google Fonts Knowledge original educational glossary; no per-term author names supplied in the selected metadata.',
        'source_text_cache_members_reused_for_build':len(sources),'source_text_cache_bytes_reused_for_build':p['source_text_bytes_already_collected_and_verified'],'new_source_download_bytes':0,'new_native_font_or_image_originals':0,'new_font_profiles_or_original_guide_articles_or_modules':0,
        'new_author_pairing_examples_or_human_preference_votes':0,'new_independent_source_repositories_or_datasets':0,'raw_material_counters_advanced':False,'old_records_rewritten_or_regenerated':False,'model_training':'not_performed',
        'limitations':[' '.join(q['source_scope_notes']), 'Only exact SHA-identical complete original paragraphs share a canonical sample. Every distinct source occurrence/body hash/span/native term reference remains intact; near-identical wording, Markdown, punctuation, excerpts, URLs and alt descriptions are not fuzzy-normalized or merged.', 'Complete original author paragraphs/occurrences are distinct from original metadata excerpts, ordinary figure captions and any separately qualified inert code fences. Source wording/Unicode/Markdown/whitespace/qualifiers/absent authors/splits remain unchanged; no source code/comments/links execute and no outside content or native bytes are requested.',
            'Exact source related_lesson occurrences reference existing guide articles by native ID; repeated relationships remain separate. Alternate-ID and URL fields, when explicitly qualified, remain inert metadata without semantic merges/redirects/navigation, rights or experimental claims. Original qualitative caption words are source descriptions, not extra prose targets, font identities, human votes or independent visual review.',
            'All prior glossary manifests/paragraphs/occurrences/terms/figures and guide/font/reference histories remain frozen by actual source-plan/script/output SHA checks. Candidate directory, original text, delivered term, unique paragraph, occurrence, source relationship and native archive grains remain separate. Original CC-BY-SA educational content does not establish linked/native rights. No raw file Git substitution, independent source/design, real vote, model weight or historical raw/Release cursor promotion.'],
        'outputs':[{'path':name,'rows':len(groups[name[:-6]]),'bytes':len(raw),'sha256':sha(raw)} for name,raw in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode();size=sum(len(raw) for raw in files.values());assert size<=p['maximum_new_payload_bytes'] and shutil.disk_usage(ROOT).free>=p['minimum_free_bytes']+size
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as directory:
        stage=Path(directory)/'verified';stage.mkdir()
        for name,raw in files.items():(stage/name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state':manifest['state'],'counts':counts,'payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--plan',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--offline',action='store_true');args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.plan,args.output)
