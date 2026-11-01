#!/usr/bin/env python3
"""Build bounded publisher provenance and new refs to immutable scoped-unresolved guide mentions."""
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
from distill_google_fonts_knowledge_increment import checked_manifest, knowledge_chain
from distill_rico_annotation_metadata import digest, encode, sha
from google_fonts_family_language_comments import literal_metadata_fields, complete_copyright_prefix, select_resolutions
from google_fonts_source_profile_resolution_ancestry_v6 import verified_seven_resolution_ancestry
from google_fonts_knowledge_source import source_ref
from distill_uswds_type_spacing import span

ROOT = Path(__file__).resolve().parents[1]
PLAN = 'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-plan.json'
PAYLOAD_REFINEMENT = 'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-payload-refinement.json'
SCRIPTS = ['build_google_fonts_source_profile_resolutions_v8.py', 'google_fonts_family_language_comments.py', 'google_fonts_source_profile_resolution_ancestry_v6.py', 'collect_reviewed_noto_serif_metadata.py', 'google_fonts_source_profile_resolution_ancestry_v5.py', 'google_fonts_family_notice_plural.py', 'google_fonts_source_profile_resolution_ancestry_v4.py', 'google_fonts_family_metadata_C_strings.py', 'google_fonts_source_profile_resolution_ancestry_v3.py', 'google_fonts_family_metadata_classification.py', 'google_fonts_source_profile_resolution_ancestry_v2.py', 'google_fonts_family_metadata_provenance_extended.py', 'google_fonts_family_metadata_provenance.py', 'google_fonts_source_profile_resolution_ancestry.py',
    'build_google_fonts_source_profile_links.py', 'collect_source_font_metadata.py', 'distill_source_font_metadata.py',
    'distill_font_knowledge.py', 'distill_google_fonts_knowledge_increment.py', 'google_fonts_knowledge_source.py',
    'distill_rico_annotation_metadata.py', 'distill_uswds_type_spacing.py']


def build(output):
    output=output.resolve(); p=json.loads((ROOT/PLAN).read_bytes()); pin=p['source_revision']
    assert (p['source_repo'],pin,p['maximum_new_download_bytes'])==('google/fonts','e7db6ca603fd4862010383ff17ffd6cc4ffac1c0',0)
    assert sha((ROOT/p['source_scope_qualification']).read_bytes())==p['source_scope_qualification_sha256']
    assert output==ROOT/p['source_provenance_and_resolution_output']
    boundary=json.loads((ROOT/PAYLOAD_REFINEMENT).read_bytes())
    assert boundary['plan']==PLAN and boundary['plan_sha256']==sha((ROOT/PLAN).read_bytes())
    assert (boundary['source_repo'],boundary['source_revision'])==(p['source_repo'],pin)
    assert boundary['source_scope_qualification']==p['source_scope_qualification'] and boundary['source_scope_qualification_sha256']==p['source_scope_qualification_sha256']
    assert boundary['source_original_sha256']=={row['path']:row['sha256'] for row in p['sources']}
    assert boundary['previous_maximum_new_payload_bytes']==p['maximum_new_payload_bytes']==524288
    assert boundary['maximum_new_derived_payload_bytes_including_profile_manifest_and_outputs']==1572864 and boundary['maximum_single_derived_file_bytes']==1048576
    assert boundary['minimum_free_bytes']==p['minimum_free_bytes']==6442450944 and boundary['pending_archive_limit_bytes']==p['pending_archive_limit_bytes']==8589934592
    assert boundary['new_source_download_bytes_authorized']==boundary['new_native_original_files_authorized']==0 and boundary['raw_material_counters_advanced'] is False
    assert boundary['old_original_knowledge_or_profile_records_rewritten'] is False and boundary['model_training']=='not_performed'
    prior=p['accepted_prior_source_only_parent_manifests']
    assert list(prior)==[f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1,85)]
    old_ids=set(); old_paths=set(); historical={}; old_profile_records=[]
    for path,h in prior.items():
        pm,pg=checked(ROOT/path,h)
        assert pm['source_repo']=='google/fonts' and pm['formal_font_profiles_promoted']==pm['native_fonts_downloaded']==0
        historical[path]={k:pm[k] for k in ('source_revision','builder_sha256','parser_helper_sha256')}
        assert all(re.fullmatch('[0-9a-f]{64}',pm[k]) for k in ('builder_sha256','parser_helper_sha256'))
        for row in pg['family-profiles.jsonl']:
            assert row['profile_id'] not in old_ids;old_ids.add(row['profile_id']);old_profile_records.append((path,row))
            old_paths.add((row['metadata_reference']['repo'],row['metadata_reference']['revision'],row['metadata_reference']['path'],row['metadata_reference']['sha256']))
    formal,fg=checked(ROOT/p['formal_font_manifest'],p['formal_font_manifest_sha256']); assert len(fg['font-families.jsonl'])==334
    new_mf=p['source_only_profile_output']+'/manifest.json'; new_sha=sha((ROOT/new_mf).read_bytes()); nm,ng=checked(ROOT/new_mf,new_sha)
    assert (nm['source_repo'],nm['source_revision'],nm['source_family_profiles'],nm['declared_variants'],nm['new_source_only_design_family_links'])==('google/fonts',pin,3,6,0)
    assert nm['prior_source_only_manifest_sha256']==prior and nm['prior_reference_manifest_sha256']==p['formal_font_manifest_sha256']
    assert nm['builder_sha256']==sha((ROOT/'scripts/distill_source_font_metadata.py').read_bytes())
    assert nm['parser_helper_sha256']==sha((ROOT/'scripts/distill_font_knowledge.py').read_bytes())
    assert nm['formal_font_profiles_promoted']==nm['native_fonts_downloaded']==nm['human_preference_labels_created']==0 and nm['raw_material_counters_advanced'] is False
    assert not ng['design-source-links.jsonl'] and [r['name'] for r in ng['family-profiles.jsonl']]==p['source_family_names_original']
    cache=ROOT/p['cache']; sources=json.loads((cache/'sources.json').read_bytes());assert sources==p['sources']
    assert nm['inputs']=={r['path']:r['sha256'] for r in sources};texts={}
    for source in sources:
        raw=(cache/source['git_blob_sha']).read_bytes();checked_source(raw,source);assert source['repo']=='google/fonts' and source['revision']==pin
        texts[source['path']]=raw.decode('utf-8')
    parents=knowledge_chain(ROOT/p['parent_knowledge_manifest'],p['parent_knowledge_manifest_sha256']); registry={};refinements={}
    def register(mf,g,identity='sample_id'):
        for file,rows in g.items():
            for row in rows:
                rr=source_ref(mf,file,row,identity);key=(rr['path'],rr['record_id']);assert key not in registry;registry[key]=(row,rr)
    for mf,pm,pg in parents:
        register(mf,pg)
        if 'source_boundary_refinement' in pm:
            rp=pm['source_boundary_refinement'];h=pm['input_fingerprint']['source_boundary_refinement_sha256'];assert sha((ROOT/rp).read_bytes())==h;refinements[rp]=h
    old_linked=[];unresolved=[];totals=collections.Counter();overlay_paths=list(p['frozen_explicit_name_overlay_manifests']);assert overlay_paths==[f'catalog/distilled/google-fonts-knowledge/explicit-name-profiles-{i:03d}/manifest.json' for i in range(1,4)]
    for ordinal,(mf,h) in enumerate(p['frozen_explicit_name_overlay_manifests'].items()):
        om,og=checked_manifest(ROOT/mf,h);register(mf,og)
        assert (om['source_repo'],om['source_revision'],om['article_content_license'])==('google/fonts',pin,'CC-BY-SA-4.0')
        for old_path,old_h in om['input_fingerprint']['all_knowledge_parent_manifests'].items():assert sha((ROOT/old_path).read_bytes())==old_h
        if ordinal==1:assert om['input_fingerprint']['frozen_prior_explicit_name_overlay_manifest_sha256']==p['frozen_explicit_name_overlay_manifests'][overlay_paths[0]]
        if ordinal==2:assert om['frozen_prior_explicit_name_overlay_manifests']==dict(list(p['frozen_explicit_name_overlay_manifests'].items())[:2])
        for file in ('source-font-mentions.jsonl','mention-profile-reference-links.jsonl','scope-unresolved-font-mentions.jsonl','source-context-font-index-deltas.jsonl'):totals[file]+=len(og[file])
        old_linked.extend(row['original_source_font_mention_ref'] for row in og['mention-profile-reference-links.jsonl'])
        unresolved.extend((row,source_ref(mf,'scope-unresolved-font-mentions.jsonl',row)) for row in og['scope-unresolved-font-mentions.jsonl'])
    assert list(totals.values())==[105,67,38,55]
    def resolve(rr):
        row,expected=registry[rr['path'],rr['record_id']];assert rr==expected;return row
    for old_mf,old_profile in old_profile_records:register(old_mf,{'family-profiles.jsonl':[old_profile]},'profile_id')
    prior_resolution_paths=p['frozen_prior_source_profile_resolution_manifests'];prior_entries=[]
    for old_mf,h in prior_resolution_paths.items():
        rm,rg=checked(ROOT/old_mf,h);register(old_mf,rg);prior_entries.append((old_mf,h,rm,rg))
        for row in rg['original-unresolved-profile-resolution-overlays.jsonl']:
            for field in ('original_scoped_unresolved_ref','original_source_font_mention_ref','original_source_context_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
            old_linked.append(row['original_source_font_mention_ref'])
        for row in rg.get('original-pairing-unresolved-profile-resolution-overlays.jsonl',[]):
            for field in ('original_pairing_example_ref','original_source_article_ref','original_source_heading_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
    ancestry=verified_seven_resolution_ancestry(prior_entries,prior_resolution_paths,{path:sha((ROOT/path).read_bytes()) for path,_,_ in parents},prior)
    already_resolved=ancestry['old_resolved_mention_identities']
    pairing_path=p['frozen_pairing_profile_overlay_manifest'];pairing_m,pairing_g=checked(ROOT/pairing_path,p['frozen_pairing_profile_overlay_manifest_sha256']);register(pairing_path,pairing_g)
    assert pairing_m['counts']['new_exact_same_version_source_only_profile_refs']==8 and pairing_m['counts']['existing_formal_profile_refs_frozen']==2
    for _,_,rm,rg in prior_entries:
        for row in rg.get('original-pairing-unresolved-profile-resolution-overlays.jsonl',[]):resolve(row['original_scoped_pairing_unresolved_ref'])
    items=[]
    for row,rr in unresolved:
        mention=resolve(row['original_source_font_mention_ref']);resolve(mention['source_context_ref']);resolve(mention['source_article_ref']);resolve(mention['original_text_record_ref'])
        if digest(row['original_source_font_mention_ref']) in already_resolved:continue
        items.append({'unresolved':row,'unresolved_ref':rr,'mention':mention,'mention_ref':row['original_source_font_mention_ref']})
    descriptors=[]
    for row in ng['family-profiles.jsonl']:
        source=row['metadata_reference'];assert row['profile_id'] not in old_ids and (source['repo'],source['revision'],source['path'],source['sha256']) not in old_paths
        assert source in sources and row['family_notice_reference'] in sources and row['name'] not in {r['name'] for r in fg['font-families.jsonl']}|{r['name'] for _,r in old_profile_records}
        descriptors.append({'row':row,'namespace':'source_only','revision':pin,'ref':source_ref(new_mf,'family-profiles.jsonl',row,'profile_id')})
    chosen=select_resolutions(items,descriptors,old_linked)
    assert [{'source_name_original':i['unresolved']['source_name_original'],'original_scoped_unresolved_ref':i['unresolved_ref'],'original_source_font_mention_ref':i['mention_ref']} for i,_ in chosen]==p['frozen_original_unresolved_reference_candidates']
    fp={'plan_sha256':sha((ROOT/PLAN).read_bytes()),'qualification_sha256':p['source_scope_qualification_sha256'],
        'current_derived_payload_boundary_refinement_sha256':sha((ROOT/PAYLOAD_REFINEMENT).read_bytes()),
        'all_knowledge_parent_manifests':{mf:sha((ROOT/mf).read_bytes()) for mf,_,_ in parents},'source_boundary_refinements':refinements,
        'frozen_explicit_name_overlay_manifests':p['frozen_explicit_name_overlay_manifests'],'accepted_prior_source_only_parent_manifests':prior,
        'frozen_prior_source_profile_resolution_manifests':prior_resolution_paths,'frozen_pairing_profile_overlay_manifest_sha256':p['frozen_pairing_profile_overlay_manifest_sha256'],
        'formal_font_manifest_sha256':p['formal_font_manifest_sha256'],'new_source_only_profile_manifest_sha256':new_sha,'source_original_sha256':nm['inputs'],
        'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        old,og=checked(output/'manifest.json',sha((output/'manifest.json').read_bytes()))
        assert old['input_fingerprint']==fp and {f.name for f in output.iterdir()}=={'manifest.json'}|{e['path'] for e in old['outputs']}
        print(json.dumps({'state':'unchanged_after_all_source_profile_knowledge_parent_script_and_output_sha_verification','counts':old['counts']}));return
    mf=str((output/'manifest.json').relative_to(ROOT));contexts=[];by_profile={};notes=[];classifications=[];repository_contexts=[];language_contexts=[]
    for descriptor in descriptors:
        profile=descriptor['row'];source=profile['metadata_reference'];notice=profile['family_notice_reference'];text=texts[source['path']];nt=texts[notice['path']]
        assert 'SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007' in nt and 'PERMISSION & CONDITIONS' in nt and 'DISCLAIMER' in nt
        parsed=literal_metadata_fields(text);prefix=complete_copyright_prefix(nt)
        row={'sample_id':'gf-source-family-metadata-provenance-'+digest([descriptor['ref'],source,notice])[:24],
            'accepted_source_only_family_profile_ref':descriptor['ref'],'source_repo':'google/fonts','source_revision':pin,'source_family_name_original':profile['name'],
            'source_metadata_reference':source,'family_specific_notice_reference':notice,**parsed,
            **prefix,
            'metadata_license_declaration_original':'OFL','adjacent_notice_grant_identified_as':'SIL Open Font License 1.1',
            'separate_guide_content_license_not_applied_to_font_files':True,'source_urls_file_maps_or_fonts_requested':False,
            'source_fields_independently_measured_as_native_glyph_or_copyright_truth':False}
        contexts.append(row);rr=source_ref(mf,'publisher-metadata-provenance-contexts.jsonl',row);by_profile[profile['profile_id']]=rr
        fields=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if field['source_field_original']=='copyright']
        if profile['name']=='Playfair':
            assert len(fields)==2 and fields[0]['source_field_original']['decoded_value_original']!=prefix['notice_copyright_prefix_original'] and fields[1]['source_field_original']['decoded_value_original']==prefix['notice_copyright_prefix_original']
            notes.append({'sample_id':'gf-source-family-complete-variant-repository-wording-'+digest([rr,fields,prefix])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_variant_copyright_field_occurrences':fields,**prefix,
                'observation_type':'complete_original_normal_variant_repository_spelling_differs_from_italic_and_adjacent_notice',
                'observation':'Preserve Playfair normal clauseggers/Playfair and italic/adjacent notice googlefonts/Playfair original complete copyright strings and source scopes. No spelling repair, repository/entity/ownership equivalence or native-rights inference.',
                'metadata_or_notice_rewritten':False,'entity_ownership_native_permission_or_restriction_waiver_inferred':False})
        extra=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original'] in ('stroke','classifications','primary_script')]
        if extra:
            assert profile['name'] in ('Playfair','Inter Tight') and len(extra)==2
            categories=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original'] in ('category','subsets')]
            classifications.append({'sample_id':'gf-source-family-original-classification-and-category-fields-'+digest([rr,extra,categories])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_extended_classification_field_occurrences':extra,
                'separate_original_category_and_declared_subset_field_occurrences':categories,
                'repeated_category_and_classifications_occurrences_preserved_in_original_order':True,
                'repeated_fields_collapsed_category_replaced_or_glyph_coverage_visual_style_inferred':False})
        if profile['name']=='Inter Tight':
            repos=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if field['source_field_original']=='repository_url']
            assert len(repos)==1 and repos[0]['source_field_original']['decoded_value_original']=='https://github.com/rsms/inter-gf-tight'
            assert all('https://github.com/rsms/inter-tight' in field['source_field_original']['decoded_value_original'] for field in fields)
            repository_contexts.append({'sample_id':'gf-source-family-original-copyright-versus-source-repository-scope-'+digest([rr,fields,repos,prefix])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_variant_copyright_field_occurrences':fields,
                'separate_original_source_repository_field_occurrence':repos[0],**prefix,
                'copyright_notice_and_source_repository_claims_kept_in_separate_scopes':True,
                'source_repositories_equated_or_native_archive_followed':False,'identity_ownership_or_native_permission_inferred':False})
        if profile['name']=='Noto Serif':
            comments=parsed['literal_inline_comments_original'];comment_by_field={row['source_scalar_field_position']:j for j,row in enumerate(comments)}
            assert len(comment_by_field)==len(comments)==774
            languages=[];booleans=[]
            for i,field in enumerate(parsed['literal_scalar_fields_original']):
                if not field['source_scope_original'] and field['source_field_original']=='languages':
                    association={'source_scalar_field_position':i,'source_language_occurrence_ordinal':field['source_field_occurrence_ordinal'],'source_inline_comment_present':i in comment_by_field}
                    if i in comment_by_field:association['source_inline_comment_position']=comment_by_field[i]
                    else:assert field['decoded_value_original']=='ak_Latn'
                    languages.append(association)
                if not field['source_scope_original'] and field['source_field_original']=='is_noto':booleans.append({'source_field_position':i,'source_field_original':field})
            assert len(languages)==775 and len(booleans)==1 and booleans[0]['source_field_original']['decoded_value_original'] is True
            assert booleans[0]['source_field_original']['source_storage_kind']=='textproto_boolean_literal'
            language_contexts.append({'sample_id':'gf-source-family-original-language-comment-boolean-associations-'+digest([rr,languages,booleans])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],
                'original_language_to_inline_comment_associations_in_original_order':languages,
                'original_explicit_is_noto_field_occurrence':booleans[0],
                'codes_comments_and_original_absence_resolve_to_complete_source_context_fields':True,
                'original_comment_text_executed_or_missing_label_filled':False,
                'language_or_is_noto_claim_promoted_to_verified_native_glyph_coverage':False})
    links=[];groups=collections.defaultdict(list)
    for item,descriptor in chosen:
        profile=descriptor['row'];mention=item['mention'];row={'sample_id':'gf-original-font-profile-resolution-'+digest([item['unresolved_ref'],item['mention_ref'],descriptor['ref']])[:24],
            'original_scoped_unresolved_ref':item['unresolved_ref'],'original_source_font_mention_ref':item['mention_ref'],
            'original_source_context_ref':mention['source_context_ref'],'source_name_original':mention['source_name_original'],'source_repo':'google/fonts','source_revision':pin,
            'accepted_source_only_family_profile_ref':descriptor['ref'],'new_original_publisher_metadata_context_ref':by_profile[profile['profile_id']],
            'original_guide_content_license':'CC-BY-SA-4.0','separate_font_metadata_license_declaration':'OFL','family_specific_notice_reference':profile['family_notice_reference'],
            'association_type':'new_exact_same_revision_source_only_metadata_ref_for_immutable_scoped_unresolved_original_mention',
            'old_scoped_unresolved_record_or_mention_rewritten':False,'native_font_availability_or_variant_resolved':False,
            'guide_grant_applied_to_font_native_files':False,'human_preference_or_visual_compatibility_inferred':False}
        links.append(row);groups[digest(mention['source_context_ref'])].append(source_ref(mf,'original-unresolved-profile-resolution-overlays.jsonl',row))
    indexes=[]
    for item,_ in chosen:
        rr=item['mention']['source_context_ref'];key=digest(rr)
        if key not in groups:continue
        refs=groups.pop(key);indexes.append({'sample_id':'gf-original-font-context-resolution-index-'+digest([rr,refs])[:24],
            'original_source_context_ref':rr,'new_original_unresolved_resolution_refs_in_original_order':refs,'old_context_or_unresolved_state_rewritten':False})
    counts={'new_source_only_family_profiles':3,'new_declared_font_variants_metadata_only':6,'new_declared_axis_ranges_metadata_only':6,
        'new_publisher_metadata_provenance_contexts':len(contexts),'new_literal_scalar_source_field_occurrences':sum(len(row['literal_scalar_fields_original']) for row in contexts),
        'new_inert_publisher_source_file_mappings':11,'new_registry_default_override_entries':0,'new_original_metadata_notice_wording_contexts':len(notes),
        'new_exact_same_revision_old_unresolved_profile_references':len(links),'new_original_context_reference_index_deltas':len(indexes),
        'new_original_literal_classification_contexts':len(classifications),'new_original_extended_classification_field_occurrences':sum(len(row['original_extended_classification_field_occurrences']) for row in classifications),
        'new_original_repeated_Playfair_category_occurrences':2,'new_original_source_repository_scope_contexts':len(repository_contexts),
        'new_original_language_annotation_contexts':len(language_contexts),'new_literal_language_occurrences':775,
        'new_literal_inline_language_comments':sum(len(row['literal_inline_comments_original']) for row in contexts),'original_language_comment_absence_occurrences':1,'new_original_explicit_boolean_fields':1,
        'new_inert_source_archive_url_fields':1,'new_inert_source_config_yaml_fields':3,
        'old_source_profile_resolution_manifests_frozen':ancestry['old_resolution_manifest_count'],'old_mention_resolution_edges_frozen':ancestry['old_mention_resolution_edges'],
        'old_context_resolution_indexes_frozen':ancestry['old_context_resolution_indexes'],'old_author_pairing_examples_frozen':6,'old_author_pairing_profile_refs_frozen':12,
        'original_notice_crlf_sequences_preserved':93,'old_source_only_parent_manifests_frozen':84,'old_source_only_family_profiles_frozen':len(old_ids),'old_formal_family_profiles_frozen':334,
        'old_explicit_overlays_frozen':3,'old_original_mentions_frozen':105,'old_exact_profile_edges_frozen':67,'old_historical_scoped_unresolved_records_frozen':38,'old_context_indexes_frozen':55}
    assert (len(contexts),len(notes),len(classifications),len(repository_contexts),len(language_contexts),len(links),len(indexes))==(3,1,2,1,1,3,3)
    assert counts['new_literal_scalar_source_field_occurrences']==914
    output_groups={'publisher-metadata-provenance-contexts':contexts,'copyright-wording-source-contexts':notes,
        'original-literal-classification-contexts':classifications,'original-source-repository-scope-contexts':repository_contexts,
        'original-language-comment-boolean-contexts':language_contexts,'original-unresolved-profile-resolution-overlays':links,'original-context-resolution-index-deltas':indexes}
    files={name+'.jsonl':''.join(encode(r)+'\n' for r in rows).encode() for name,rows in output_groups.items()}
    manifest={'state':'new_same_revision_source_only_font_metadata_provenance_and_original_unresolved_reference_deltas_prepared','plan':PLAN,'derived_payload_boundary_refinement':PAYLOAD_REFINEMENT,
        'source_repo':'google/fonts','source_revision':pin,'input_fingerprint':fp,'source_only_profile_manifest':new_mf,
        'historical_accepted_profile_producer_fingerprints_preserved':historical,'counts':counts,
        'source_text_bytes_already_collected_and_verified':45659,'new_source_download_bytes_by_this_builder':0,
        'old_artifacts_rewritten':False,'new_original_author_prose_samples':0,'new_human_preference_votes':0,'new_native_original_files':0,
        'new_independent_designs_or_source_candidates':0,'new_original_author_pairing_examples':0,'new_author_pairing_profile_reference_edges':0,'raw_material_counters_advanced':False,'model_training':'not_performed',
        'limitations':['Three metadata-only family profiles retain six declared variants/six axes, all 914 scalar occurrences/26 message blocks and exact original C lexemes/decoded values/Unicode/UTF8 spans. Eleven source-file maps/three config paths/one Noto source archive URL are inert publisher fields; no font binaries, URLs, config, archives, code or comments executed or fetched.',
            'Noto 775 language declarations retain order/ordinals; 774 whole inline comments retain original field identity, whitespace gaps and Unicode/UTF8 spans. The ak_Latn field has no comment, represented by an explicit absent association with no invented label or null text. Original is_noto true is a boolean with explicit presence/lexeme/type, not a number or string. No declared language/subset/is_noto claim establishes verified native glyph coverage.',
            'Playfair categories DISPLAY/SERIF preserve their original order independently of stroke SERIF/classifications DISPLAY; Inter Tight category/stroke SANS_SERIF and classification DISPLAY remain separate. Original Playfair normal copyright clauseggers versus italic/notice googlefonts and Inter Tight copyright/notice inter-tight versus source repository inter-gf-tight remain literal separate claims, not repaired or equated. Playfair notice preserves 93 CRLF.',
            'Only three new exact old-mention refs/three existing context-index deltas are added. All seven prior resolution manifests/30 old edges/27 index delta records, 84 source-only batches/245 families/334 formal profiles, old 105 mentions/67 direct refs/38 historical scoped-unresolved/55 indexes, six author examples/twelve pairing refs and 26 original knowledge manifests/85 guides/ten modules remain frozen. No new author prose/example, independent source/design, native original, real vote, weight or raw archive cursor.',
            'Small source cache is verified by fixed repository revision/path/size/Git blob/SHA; the separately reviewed Noto completion reader uses fixed two-member size/hash limits without modifying the accepted 16 KiB collector. Guide CC-BY-SA and individual family-specific OFL identification stay separate; no native-rights promotion or legal equivalence inferred.'],
        'outputs':[{'path':name,'rows':len(output_groups[name[:-6]]),'bytes':len(raw),'sha256':sha(raw)} for name,raw in files.items()]}
    files['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode();size=sum(len(raw) for raw in files.values())
    profile_files=list((ROOT/new_mf).parent.iterdir())
    assert size+sum(f.stat().st_size for f in profile_files)<=boundary['maximum_new_derived_payload_bytes_including_profile_manifest_and_outputs']
    assert max([len(raw) for raw in files.values()]+[f.stat().st_size for f in profile_files])<=boundary['maximum_single_derived_file_bytes']
    assert shutil.disk_usage(ROOT).free>=p['minimum_free_bytes']+size
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as directory:
        stage=Path(directory)/'verified';stage.mkdir()
        for name,raw in files.items():(stage/name).write_bytes(raw)
        stage.rename(output)
    print(json.dumps({'state':manifest['state'],'counts':counts,'payload_bytes':size}))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(args.output)
