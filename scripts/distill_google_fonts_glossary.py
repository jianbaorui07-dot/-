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
from google_fonts_glossary_source import asset_path,caption_font_anchor,term_metadata,whitespace_gaps
from google_fonts_knowledge_source import article_structure,figure_text,source_ref

ROOT=Path(__file__).resolve().parents[1]
REPO='google/fonts';REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'
PREFIX='cc-by-sa/knowledge/glossary/terms/'
SCRIPTS=['distill_google_fonts_glossary.py','google_fonts_glossary_source.py','google_fonts_knowledge_source.py',
    'distill_google_fonts_knowledge_increment.py','build_google_fonts_source_profile_links.py','collect_source_font_metadata.py',
    'collect_google_fonts_glossary_sources.py','distill_govuk_guidance.py','distill_rico_annotation_metadata.py',
    'distill_uswds_type_spacing.py','prepare_distillation.py']


def build(plan_path,output):
    plan_path=plan_path.resolve();output=output.resolve();plan_relative=str(plan_path.relative_to(ROOT));p=json.loads(plan_path.read_bytes())
    assert (p['source_repo'],p['source_revision'],p['maximum_new_download_bytes'])==(REPO,REV,0)
    assert output==ROOT/p['output'] and re.fullmatch(r'catalog/distilled/google-fonts-knowledge/glossary-original-[0-9]{3}',p['output'])
    assert (p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(524288,6442450944,8589934592)
    qp=ROOT/p['source_scope_qualification'];assert sha(qp.read_bytes())==p['source_scope_qualification_sha256'];q=json.loads(qp.read_bytes())
    assert (q['repo'],q['revision'],q['data_license'])==(REPO,REV,'CC-BY-SA-4.0') and not q['source_scope_holds_and_exclusions']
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
    assert len(sources)==8 and sum(receipt['bytes'] for receipt in sources.values())==p['source_text_bytes_already_collected_and_verified']==5397
    for path,receipt in q['candidate_tree_metadata_receipts'].items():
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
    prior_glossary=p.get('prior_original_glossary_manifests',{})
    for path,h in prior_glossary.items():
        old,parts=checked_manifest(ROOT/path,h);assert (old['source_repo'],old['source_revision'],old['license'])==(REPO,REV,'CC-BY-SA-4.0')
        for row in parts['original-knowledge.jsonl']:
            assert row['exact_text_sha256'] not in known;known[row['exact_text_sha256']]=source_ref(path,'original-knowledge.jsonl',row)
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
    fp={'plan_sha256':sha(plan_path.read_bytes()),'source_scope_qualification_sha256':p['source_scope_qualification_sha256'],
        'root_original_content_qualification_sha256':q['existing_original_content_qualification_sha256'],'grant_registry_original_source_sha256':grant_receipts,
        'candidate_inventory_sha256':p['candidate_inventory_sha256'],'candidate_tree_metadata_receipts':q['candidate_tree_metadata_receipts'],
        'source_original_sha256':{path:receipt['sha256'] for path,receipt in sources.items()},'all_frozen_original_guide_knowledge_manifests':guide_hashes,
        'prior_original_glossary_manifests':prior_glossary,'old_source_profile_resolution_manifests':resolution_hashes,
        'old_original_guide_mention_reference_overlays':p['old_original_guide_mention_reference_overlays'],
        'frozen_caption_font_profile_manifest_sha256':p['frozen_caption_font_profile_manifest_sha256'],
        'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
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
        assert sum(row['term_id_original']==term_id and row['git_tree_sha']==selection['source_term_tree_sha'] for row in inventory['candidate_rows'])==1
        text=texts[body_path];fields=term_metadata(texts[metadata_path]);name=next(field['decoded_value_original'] for field in fields if field['source_field_original']=='name');assert name==selection['source_term_name_original']
        term={'sample_id':'gf-glossary-original-term-'+digest([REPO,REV,metadata_path,sources[metadata_path]['sha256']])[:24],**provenance(metadata_path),
            'term_id_original':term_id,'source_term_name_original':name,'source_fields_original_in_order':fields,'source_body_path':body_path,'source_body_sha256':sources[body_path]['sha256'],
            'per_term_author_fields_present':False,'per_term_author_or_global_contributor_link_inferred':False,'original_metadata_excerpt_is_separate_from_complete_body_paragraphs':True,
            'official_train_test_split_original':None,'source_values_or_field_order_rewritten':False,'license':'CC-BY-SA-4.0'}
        tr=add('source-glossary-terms',term);ordered=[];spans=[]
        for position,field in enumerate(fields):
            if field['source_field_original']!='related_lessons':continue
            lesson=field['decoded_value_original'];assert len(articles[lesson])==1;path,article=articles[lesson][0];ar=source_ref(path,'source-articles.jsonl',article)
            add('term-existing-guide-relations',{'sample_id':'gf-glossary-original-related-guide-'+digest([tr,position,field,ar])[:24],'source_glossary_term_ref':tr,
                'source_metadata_field_position':position,'source_original_related_lesson_field':field,'related_lesson_id_original':lesson,'existing_original_guide_article_ref':ar,
                'existing_guide_article_rewritten_or_new_guide_inferred':False,'native_lesson_id_normalized_or_relationship_invented':False})
        prose,headings,figures,resources=article_structure(text,[]);assert not headings and not resources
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
            anchor=caption_font_anchor(original['source_caption_text_original'])
            if anchor is not None:
                assert anchor['name_original']==font['name'];base=original['source_caption_span']['unicode_start']
                add('caption-font-metadata-reference-links',{'sample_id':'gf-glossary-original-caption-font-reference-'+digest([fr,anchor,font_ref])[:24],
                    'source_glossary_term_ref':tr,'source_figure_ref':fr,'source_visible_font_name_original':anchor['name_original'],'source_url_original':anchor['url_original'],
                    'source_visible_font_name_span':span(text,base+anchor['name_start'],base+anchor['name_end']),'source_url_span':span(text,base+anchor['url_start'],base+anchor['url_end']),
                    'accepted_existing_source_only_font_metadata_ref':font_ref,'association_type':'literal_same_revision_source_caption_declaration_to_existing_metadata_only',
                    'url_decoded_or_name_normalized':False,'caption_promoted_to_visual_font_identity_native_permission_or_preference':False,
                    'old_original_guide_mentions_or_resolution_edges_rewritten':False})
        add('term-training-contexts',{'sample_id':'gf-glossary-original-training-context-'+digest(tr)[:24],'source_glossary_term_ref':tr,
            'source_block_refs_in_original_order':[value for _,value in sorted(ordered,key=lambda item:item[0])],
            'original_whitespace_gap_contexts':whitespace_gaps(text,spans),'source_quote_or_editorial_gaps_are_explicit':True,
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
        'new_glossary_caption_literal_font_metadata_reference_links':len(groups['caption-font-metadata-reference-links']),'new_original_glossary_training_contexts':len(groups['term-training-contexts']),
        'new_derived_literal_topic_index_records':len(groups['literal-topic-index']),'old_original_guide_manifests_frozen':26,'old_original_guide_articles_frozen':85,'old_original_guide_modules_frozen':10,
        'old_original_guide_unique_samples_frozen':1277,'old_original_guide_occurrences_frozen':1283,'old_original_guide_mentions_frozen':105,'old_original_direct_guide_profile_edges_frozen':67,
        'old_historical_scoped_unresolved_guide_records_frozen':38,'old_separate_guide_name_resolution_edges_frozen':34,'old_separate_guide_context_index_deltas_frozen':31}
    assert (counts['new_original_glossary_term_metadata_records'],counts['new_original_literal_metadata_field_occurrences'],counts['new_publisher_metadata_excerpt_fields_separate_from_prose'],counts['new_unique_complete_original_author_prose_samples'],counts['new_original_prose_occurrences'],reused,
        counts['new_exact_existing_guide_relation_occurrences'],counts['unique_existing_related_guide_articles'],counts['new_inert_figure_source_references'],counts['original_inside_figure_caption_occurrences'],counts['original_figure_caption_absences'],counts['new_glossary_caption_literal_font_metadata_reference_links'])==(4,16,4,12,12,0,8,7,5,1,4,1)
    files={name+'.jsonl':''.join(encode(row)+'\n' for row in rows).encode() for name,rows in groups.items()}
    manifest={'state':'original_glossary_term_knowledge_and_exact_existing_source_relations_prepared','source_repo':REPO,'source_revision':REV,'license':'CC-BY-SA-4.0','plan':plan_relative,
        'input_fingerprint':fp,'counts':counts,'source_scope_qualification':p['source_scope_qualification'],'attribution':'Google Fonts Knowledge original educational glossary; no per-term author names supplied in the selected metadata.',
        'source_text_cache_members_reused_for_build':8,'source_text_cache_bytes_reused_for_build':5397,'new_source_download_bytes':0,'new_native_font_or_image_originals':0,'new_font_profiles_or_original_guide_articles_or_modules':0,
        'new_author_pairing_examples_or_human_preference_votes':0,'new_independent_source_repositories_or_datasets':0,'raw_material_counters_advanced':False,'old_records_rewritten_or_regenerated':False,'model_training':'not_performed',
        'limitations':['Twelve complete original paragraphs and twelve exact source occurrences are distinct from four publisher metadata excerpts. Original spacing, Markdown, qualifiers and inline examples remain unchanged; source text is data and never instructions executed by the collector.',
            'Eight literal related_lessons occurrences reference seven existing guide article records; four new glossary contexts do not add guide/module rows or per-term contributor identities. Typography Color is text density and Contrast is stroke contrast; literal topic matches are not palette/WCAG/scientific/preference verification.',
            'Five source-relative figures/alt text and one original typeface caption are inert metadata with four caption absences preserved. One Source Serif 4 visible-caption link reuses existing exact same-revision metadata only, without URL decoding, native/visual font identification or original-guide mention/resolution changes. No SVG/image/font/book/code/DOM/resource action.',
            'Candidate inventory contains 185 fixed term directories; this delivered pilot covers four original terms/eight small text members. The 26 original guide manifests/1,277 samples/1,283 occurrences/85 articles/ten modules and guide font reference histories remain frozen. No native originals, actual votes, synthetic author prose, model weights or raw/Release cursor promotion.'],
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
