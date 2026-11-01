#!/usr/bin/env python3
"""Independently reconstruct publisher proto/notice facts and immutable guide-reference deltas."""
import argparse
import collections
import fcntl
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import unicodedata

from gfmetadata import FamilyProto, text_format
from google.protobuf.text_encoding import CUnescape
from validate_google_fonts_knowledge import ref
from validate_google_fonts_knowledge_increment import chain
from validate_uswds_font_metadata import digest, frozen, sha, span

ROOT=Path(__file__).resolve().parents[1]
REV='e7db6ca603fd4862010383ff17ffd6cc4ffac1c0'


def token_fields(text):
    """Recursive token stream with inert comment tokens, independent of the line/stack producer."""
    pattern=r'(?P<string>"(?:[^"\\]|\\.)*")|(?P<comment>#[^\r\n]*)|(?P<word>[a-zA-Z_][a-zA-Z0-9_]*)|(?P<number>[-+]?[0-9]+(?:\.[0-9]+)?)|(?P<punct>[{}:])'
    original_tokens=list(re.finditer(pattern,text));cursor=0
    for token in original_tokens:
        assert not text[cursor:token.start()].strip();cursor=token.end()
    assert not text[cursor:].strip()
    comment_tokens=[token for token in original_tokens if token.lastgroup=='comment']
    tokens=[token for token in original_tokens if token.lastgroup!='comment']
    fields=[];blocks=[];comments=[];used_comments=set()
    def line_start(position):return text.rfind('\n',0,position)+1
    def line_end(position):
        end=text.find('\n',position);end=len(text) if end<0 else end
        return end-1 if end and text[end-1]=='\r' else end
    def message(index,scope):
        count=collections.Counter()
        while index<len(tokens) and tokens[index].group()!='}':
            name=tokens[index].group();start=line_start(tokens[index].start());assert re.fullmatch('[a-z_][a-z0-9_]*',name)
            ordinal=count[name];count[name]+=1;index+=1
            if tokens[index].group()=='{':
                path=scope+[{'message_name_original':name,'message_occurrence_ordinal':ordinal}];index=message(index+1,path)
                assert tokens[index].group()=='}';blocks.append({'source_scope_original':path,'source_block_span':span(text,start,line_end(tokens[index].end()))});index+=1
            else:
                assert tokens[index].group()==':';index+=1;token=tokens[index];lexeme=token.group()
                if token.lastgroup=='string':value=CUnescape(lexeme[1:-1]).decode('utf8');kind='textproto_string'
                elif lexeme in ('true','false'):
                    assert name=='is_noto' and not scope;value=lexeme=='true';kind='textproto_boolean_literal'
                else:
                    assert token.lastgroup=='number';value=float(lexeme) if '.' in lexeme else int(lexeme);kind='textproto_numeric_literal'
                end=line_end(token.end());position=len(fields)
                fields.append({'source_scope_original':scope,'source_field_original':name,'source_field_occurrence_ordinal':ordinal,
                    'source_storage_kind':kind,'decoded_value_original':value,'source_lexeme_original':lexeme,
                    'source_value_span':span(text,token.start(),token.end()),'source_field_span':span(text,start,end)})
                candidates=[comment for comment in comment_tokens if token.end()<=comment.start()<end]
                assert len(candidates)<=1
                if candidates:
                    comment=candidates[0];assert name=='languages' and not scope and comment.start() not in used_comments
                    used_comments.add(comment.start());assert not text[token.end():comment.start()].strip()
                    comments.append({'source_scalar_field_position':position,'source_scope_original':scope,'source_field_original':name,
                        'source_field_occurrence_ordinal':ordinal,'comment_original':comment.group(),
                        'source_comment_span':span(text,comment.start(),comment.end()),'source_value_to_comment_gap_span':span(text,token.end(),comment.start())})
                index+=1
        return index
    assert message(0,[])==len(tokens) and len(used_comments)==len(comment_tokens)
    blocks.sort(key=lambda row:row['source_block_span']['unicode_start'])
    return {'literal_scalar_fields_original':fields,'message_blocks_original':blocks,'literal_inline_comments_original':comments}


def validate(output):
    output=output.resolve();mf=str((output/'manifest.json').relative_to(ROOT));m,g=frozen(output/'manifest.json');p=json.loads((ROOT/m['plan']).read_bytes());fp=m['input_fingerprint']
    assert (m['source_repo'],m['source_revision'])==(p['source_repo'],p['source_revision'])==('google/fonts',REV)
    assert fp['plan_sha256']==sha((ROOT/m['plan']).read_bytes()) and fp['qualification_sha256']==p['source_scope_qualification_sha256']==sha((ROOT/p['source_scope_qualification']).read_bytes())
    assert p['maximum_new_download_bytes']==0 and p['new_original_small_text_bytes_already_verified']==45659
    assert {f.name for f in output.iterdir()}=={'manifest.json'}|{e['path'] for e in m['outputs']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parents=chain(ROOT/p['parent_knowledge_manifest'],p['parent_knowledge_manifest_sha256']);assert fp['all_knowledge_parent_manifests']=={path:sha((ROOT/path).read_bytes()) for path,_,_ in parents}
    registry={};refinements={}
    def add(path,groups,identity='sample_id'):
        for file,rows in groups.items():
            for row in rows:
                rr=ref(path,file,row,identity);key=(rr['path'],rr['record_id']);assert key not in registry;registry[key]=(row,rr)
    def resolve(rr):
        row,expected=registry[rr['path'],rr['record_id']];assert rr==expected;return row
    for path,pm,pg in parents:
        add(path,pg)
        if 'source_boundary_refinement' in pm:
            rp=pm['source_boundary_refinement'];h=pm['input_fingerprint']['source_boundary_refinement_sha256'];assert sha((ROOT/rp).read_bytes())==h;refinements[rp]=h
    assert fp['source_boundary_refinements']==refinements
    prior=p['accepted_prior_source_only_parent_manifests'];assert fp['accepted_prior_source_only_parent_manifests']==prior
    assert list(prior)==[f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1,85)]
    old_ids=set();old_names=set();old_source_ids=set();historical={}
    for path,h in prior.items():
        assert sha((ROOT/path).read_bytes())==h;pm,pg=frozen(ROOT/path)
        assert pm['source_repo']=='google/fonts' and type(pm['formal_font_profiles_promoted']) is int and type(pm['native_fonts_downloaded']) is int
        assert pm['formal_font_profiles_promoted']==pm['native_fonts_downloaded']==0
        historical[path]={k:pm[k] for k in ('source_revision','builder_sha256','parser_helper_sha256')}
        assert all(re.fullmatch('[0-9a-f]{64}',pm[k]) for k in ('builder_sha256','parser_helper_sha256'))
        for row in pg['family-profiles.jsonl']:
            assert row['profile_id'] not in old_ids;old_ids.add(row['profile_id']);old_names.add(row['name']);s=row['metadata_reference']
            assert s['revision']==pm['source_revision'] and row['native_font_availability_rechecked'] is row['native_variant_or_visual_verification_performed'] is False
            old_source_ids.add((s['repo'],s['revision'],s['path'],s['sha256']))
        add(path,{'family-profiles.jsonl':pg['family-profiles.jsonl']},'profile_id')
    assert len(old_ids)==245 and historical==m['historical_accepted_profile_producer_fingerprints_preserved']
    assert historical['catalog/distilled/font-knowledge/source-only-batch-077/manifest.json']['source_revision']=='8a0fa97c7404cf2f1f8935a4c0a643b617da3642'
    formal=p['formal_font_manifest'];assert sha((ROOT/formal).read_bytes())==p['formal_font_manifest_sha256']==fp['formal_font_manifest_sha256'];fm,fg=frozen(ROOT/formal)
    assert (fm['source_repo'],fm['source_revision'],len(fg['font-families.jsonl']))==('google/fonts',REV,334)
    old_names.update(row['name'] for row in fg['font-families.jsonl']);add(formal,{'font-families.jsonl':fg['font-families.jsonl']},'profile_id')
    new=p['source_only_profile_output']+'/manifest.json';assert m['source_only_profile_manifest']==new and sha((ROOT/new).read_bytes())==fp['new_source_only_profile_manifest_sha256'];nm,ng=frozen(ROOT/new)
    assert nm['prior_source_only_manifest_sha256']==prior and nm['prior_reference_manifest_sha256']==p['formal_font_manifest_sha256']
    assert nm['builder_sha256']==sha((ROOT/'scripts/distill_source_font_metadata.py').read_bytes()) and nm['parser_helper_sha256']==sha((ROOT/'scripts/distill_font_knowledge.py').read_bytes())
    assert nm['gfmetadata_version']==importlib.metadata.version('gfmetadata') and nm['protobuf_version']==importlib.metadata.version('protobuf')
    assert (nm['source_repo'],nm['source_revision'],nm['source_family_profiles'],nm['declared_variants'],nm['new_source_only_design_family_links'])==('google/fonts',REV,3,6,0)
    assert nm['formal_font_profiles_promoted']==nm['native_fonts_downloaded']==nm['human_preference_labels_created']==0 and nm['raw_material_counters_advanced'] is False
    cache=ROOT/p['cache'];sources=json.loads((cache/'sources.json').read_bytes());assert sources==p['sources'];texts={}
    for s in sources:
        raw=(cache/s['git_blob_sha']).read_bytes();assert (s['repo'],s['revision'])==('google/fonts',REV)
        assert len(raw)==s['bytes'] and sha(raw)==s['sha256'] and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==s['git_blob_sha'];texts[s['path']]=raw.decode()
    assert len(sources)==6 and sum(s['bytes'] for s in sources)==45659 and nm['inputs']==fp['source_original_sha256']=={s['path']:s['sha256'] for s in sources}
    expected_profiles=[];proto_by_name={}
    def present(message,names):return {name:getattr(message,name) for name in names if message.HasField(name)}
    for s in sources:
        if not s['path'].endswith('/METADATA.pb'):continue
        family=FamilyProto();text_format.Parse(texts[s['path']],family);proto_by_name[family.name]=family
        assert family.name not in old_names and family.license=='OFL';parent=str(Path(s['path']).parent);notice=next(t for t in sources if t['path']==parent+'/OFL.txt')
        pid='source-font-family-'+sha(json.dumps([s['path'],s['sha256']],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())[:24]
        assert pid not in old_ids and (s['repo'],s['revision'],s['path'],s['sha256']) not in old_source_ids
        variants=[{**present(font,('name','style','weight','filename','post_script_name','full_name')),'source_path':parent+'/'+font.filename} for font in family.fonts]
        expected_profiles.append({'profile_id':pid,**present(family,('name','designer','license','date_added')),'category':list(family.category),'subsets':list(family.subsets),
            'axes':[present(axis,('tag','min_value','max_value')) for axis in family.axes],'font_variants':variants,'source_fields_present':[f.name for f,_ in family.ListFields()],
            'evidence_type':'publisher_metadata_only_no_formal_asset_promotion','glyph_coverage_independently_checked':False,
            'metadata_reference':s,'family_notice_reference':notice,'native_font_availability_rechecked':False,'native_variant_or_visual_verification_performed':False})
    assert expected_profiles==ng['family-profiles.jsonl'] and not ng['design-source-links.jsonl'];assert [r['name'] for r in expected_profiles]==['Playfair','Inter Tight','Noto Serif']
    # Independently verify the old design reference table yields no new links for this batch.
    reference_path=ROOT/Path(formal).parent/'design-font-references.jsonl';reference_raw=reference_path.read_bytes();entry=next(e for e in fm['outputs'] if e['path']==reference_path.name)
    assert sha(reference_raw)==entry['sha256']==nm['prior_reference_sha256'] and len(reference_raw)==entry['bytes']
    keys={' '.join(unicodedata.normalize('NFC',r['name']).casefold().split()) for r in expected_profiles}
    for row in fg['design-font-references.jsonl']:
        match=re.fullmatch(r'(.+)--([0-9]{1,4})',row['source_font_reference']);name=match[1] if match else row['source_font_reference']
        assert ' '.join(unicodedata.normalize('NFC',name).casefold().split()) not in keys
    old_overlays=p['frozen_explicit_name_overlay_manifests'];assert fp['frozen_explicit_name_overlay_manifests']==old_overlays
    assert list(old_overlays)==[f'catalog/distilled/google-fonts-knowledge/explicit-name-profiles-{i:03d}/manifest.json' for i in range(1,4)]
    totals=collections.Counter();unresolved=[];old_linked=set();previous=None
    for ordinal,(path,h) in enumerate(old_overlays.items()):
        assert sha((ROOT/path).read_bytes())==h;om,og=frozen(ROOT/path);add(path,og)
        assert (om['source_repo'],om['source_revision'],om['article_content_license'])==('google/fonts',REV,'CC-BY-SA-4.0')
        for script,script_h in om['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==script_h
        for old_path,old_h in om['input_fingerprint']['all_knowledge_parent_manifests'].items():assert sha((ROOT/old_path).read_bytes())==old_h
        if ordinal==1:assert om['input_fingerprint']['frozen_prior_explicit_name_overlay_manifest_sha256']==previous
        if ordinal==2:assert om['frozen_prior_explicit_name_overlay_manifests']==dict(list(old_overlays.items())[:2])
        for file in ('source-font-mentions.jsonl','mention-profile-reference-links.jsonl','scope-unresolved-font-mentions.jsonl','source-context-font-index-deltas.jsonl'):totals[file]+=len(og[file])
        old_linked.update(digest(r['original_source_font_mention_ref']) for r in og['mention-profile-reference-links.jsonl']);unresolved.extend((r,ref(path,'scope-unresolved-font-mentions.jsonl',r)) for r in og['scope-unresolved-font-mentions.jsonl']);previous=h
    assert list(totals.values())==[105,67,38,55]
    prior_resolution_paths=p['frozen_prior_source_profile_resolution_manifests'];assert fp['frozen_prior_source_profile_resolution_manifests']==prior_resolution_paths
    prior_paths=[f'catalog/distilled/google-fonts-knowledge/source-profile-resolutions-{i:03d}/manifest.json' for i in (1,2,3,4,5,6,7)];assert list(prior_resolution_paths)==prior_paths
    already_resolved=set();old_resolution_indexes=0;old_pair_resolved=set();old_record_ids=set();prior_groups=[]
    for ordinal,(old_mf,h) in enumerate(prior_resolution_paths.items()):
        assert sha((ROOT/old_mf).read_bytes())==h;rm,rg=frozen(ROOT/old_mf);add(old_mf,rg);prior_groups.append((old_mf,rm,rg))
        for script,script_h in rm['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==script_h
        assert rm['input_fingerprint']['new_source_only_profile_manifest_sha256']==prior[rm['source_only_profile_manifest']]
        assert rm['input_fingerprint']['all_knowledge_parent_manifests']==fp['all_knowledge_parent_manifests']
        if ordinal==0:assert 'frozen_prior_source_profile_resolution_manifests' not in rm['input_fingerprint']
        else:assert rm['input_fingerprint']['frozen_prior_source_profile_resolution_manifests']=={path:prior_resolution_paths[path] for path in prior_paths[:ordinal]}
        assert (len(rg['original-unresolved-profile-resolution-overlays.jsonl']),len(rg['original-context-resolution-index-deltas.jsonl']))==((6,6),(9,9),(3,3),(3,3),(3,1),(3,3),(3,2))[ordinal]
        for output_rows in rg.values():
            for row in output_rows:assert row['sample_id'] not in old_record_ids;old_record_ids.add(row['sample_id'])
        for row in rg['original-unresolved-profile-resolution-overlays.jsonl']:
            for field in ('original_scoped_unresolved_ref','original_source_font_mention_ref','original_source_context_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
            key=digest(row['original_source_font_mention_ref']);assert key not in already_resolved and key not in old_linked;already_resolved.add(key)
        old_resolution_indexes+=len(rg['original-context-resolution-index-deltas.jsonl'])
    assert (len(already_resolved),old_resolution_indexes)==(30,27);old_linked.update(already_resolved)
    pairing_path=p['frozen_pairing_profile_overlay_manifest'];pairing_h=p['frozen_pairing_profile_overlay_manifest_sha256'];assert sha((ROOT/pairing_path).read_bytes())==pairing_h==fp['frozen_pairing_profile_overlay_manifest_sha256'];pairing_m,pairing_g=frozen(ROOT/pairing_path);add(pairing_path,pairing_g)
    for script,h in pairing_m['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==h
    assert len(pairing_g['profile-reference-overlays.jsonl'])==8 and pairing_m['counts']['existing_formal_profile_refs_frozen']==2
    for _,rm,rg in prior_groups:
        for row in rg.get('original-pairing-unresolved-profile-resolution-overlays.jsonl',[]):
            for field in ('original_scoped_pairing_unresolved_ref','original_pairing_example_ref','original_source_article_ref','original_source_heading_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
            position=row['source_name_position_original'];assert type(position) is int;key=(digest(row['original_pairing_example_ref']),position);assert key not in old_pair_resolved;old_pair_resolved.add(key)
            assert row['new_author_pairing_example_created'] is row['human_vote_strict_preference_or_visual_compatibility_inferred'] is False
    assert len(old_pair_resolved)==2
    expected_contexts=[];by_profile={};notes=[];classifications=[];repository_contexts=[];language_contexts=[];scalar_count=0;mapping_count=0;axis_count=0;override_count=0;block_count=crlf_count=config_count=archive_count=0
    for profile in expected_profiles:
        s=profile['metadata_reference'];notice=profile['family_notice_reference'];text=texts[s['path']];nt=texts[notice['path']];parsed=token_fields(text);prefix_lines=[]
        for line in nt.splitlines(keepends=True):
            if not line.strip():break
            prefix_lines.append(line)
        prefix=''.join(prefix_lines).rstrip('\r\n');prefix_data={'notice_copyright_prefix_original':prefix,'notice_copyright_prefix_span':span(nt,0,len(prefix)),'notice_original_line_ending_counts':{'crlf':sum(line.endswith('\r\n') for line in nt.splitlines(keepends=True)),'bare_lf':sum(line.endswith('\n') and not line.endswith('\r\n') for line in nt.splitlines(keepends=True)),'bare_cr':sum(line.endswith('\r') for line in nt.splitlines(keepends=True))}}
        assert prefix.startswith('Copyright') and 'SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007' in nt and 'PERMISSION & CONDITIONS' in nt and 'TERMINATION' in nt and 'DISCLAIMER' in nt
        pr=ref(new,'family-profiles.jsonl',profile,'profile_id');row={'sample_id':'gf-source-family-metadata-provenance-'+digest([pr,s,notice])[:24],
            'accepted_source_only_family_profile_ref':pr,'source_repo':'google/fonts','source_revision':REV,'source_family_name_original':profile['name'],
            'source_metadata_reference':s,'family_specific_notice_reference':notice,**parsed,**prefix_data,
            'metadata_license_declaration_original':'OFL','adjacent_notice_grant_identified_as':'SIL Open Font License 1.1','separate_guide_content_license_not_applied_to_font_files':True,
            'source_urls_file_maps_or_fonts_requested':False,'source_fields_independently_measured_as_native_glyph_or_copyright_truth':False}
        expected_contexts.append(row);rr=ref(mf,'publisher-metadata-provenance-contexts.jsonl',row);by_profile[profile['name']]=rr
        scalar_count+=len(parsed['literal_scalar_fields_original']);family=proto_by_name[profile['name']];mapping_count+=len(family.source.files);axis_count+=len(family.axes);override_count+=len(family.registry_default_overrides);block_count+=len(parsed['message_blocks_original']);crlf_count+=prefix_data['notice_original_line_ending_counts']['crlf'];config_count+=int(family.source.HasField('config_yaml'));archive_count+=int(family.source.HasField('archive_url'))
        for field in parsed['literal_scalar_fields_original']:
            a,b=field['source_value_span']['unicode_start'],field['source_value_span']['unicode_end'];assert text[a:b]==field['source_lexeme_original']
        fields=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if field['source_field_original']=='copyright'];assert len(fields)==len(family.fonts)
        if profile['name']=='Playfair':
            assert len(fields)==2 and fields[0]['source_field_original']['decoded_value_original']=='Copyright 2005 The Playfair Project Authors (https://github.com/clauseggers/Playfair)'
            assert fields[1]['source_field_original']['decoded_value_original']==prefix=='Copyright 2005 The Playfair Project Authors (https://github.com/googlefonts/Playfair)'
            notes.append({'sample_id':'gf-source-family-complete-variant-repository-wording-'+digest([rr,fields,prefix_data])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_variant_copyright_field_occurrences':fields,**prefix_data,
                'observation_type':'complete_original_normal_variant_repository_spelling_differs_from_italic_and_adjacent_notice',
                'observation':'Preserve Playfair normal clauseggers/Playfair and italic/adjacent notice googlefonts/Playfair original complete copyright strings and source scopes. No spelling repair, repository/entity/ownership equivalence or native-rights inference.',
                'metadata_or_notice_rewritten':False,'entity_ownership_native_permission_or_restriction_waiver_inferred':False})
        extra=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original'] in ('stroke','classifications','primary_script')]
        if extra:
            expected={'Playfair':[('stroke','SERIF'),('classifications','DISPLAY')],'Inter Tight':[('stroke','SANS_SERIF'),('classifications','DISPLAY')]}
            assert [(row['source_field_original']['source_field_original'],row['source_field_original']['decoded_value_original']) for row in extra]==expected[profile['name']]
            if profile['name']=='Playfair':assert list(family.category)==['DISPLAY','SERIF']
            categories=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original'] in ('category','subsets')]
            classifications.append({'sample_id':'gf-source-family-original-classification-and-category-fields-'+digest([rr,extra,categories])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_extended_classification_field_occurrences':extra,
                'separate_original_category_and_declared_subset_field_occurrences':categories,
                'repeated_category_and_classifications_occurrences_preserved_in_original_order':True,
                'repeated_fields_collapsed_category_replaced_or_glyph_coverage_visual_style_inferred':False})
        if profile['name']=='Inter Tight':
            repos=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if field['source_field_original']=='repository_url']
            assert len(repos)==1 and repos[0]['source_field_original']['decoded_value_original']==family.source.repository_url=='https://github.com/rsms/inter-gf-tight'
            assert len(fields)==2 and all(field['source_field_original']['decoded_value_original']==prefix=='Copyright 2022 The Inter Project Authors (https://github.com/rsms/inter-tight)' for field in fields)
            repository_contexts.append({'sample_id':'gf-source-family-original-copyright-versus-source-repository-scope-'+digest([rr,fields,repos,prefix_data])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_variant_copyright_field_occurrences':fields,
                'separate_original_source_repository_field_occurrence':repos[0],**prefix_data,
                'copyright_notice_and_source_repository_claims_kept_in_separate_scopes':True,
                'source_repositories_equated_or_native_archive_followed':False,'identity_ownership_or_native_permission_inferred':False})
        if profile['name']=='Noto Serif':
            language_fields=[(i,field) for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original']=='languages']
            assert [field['decoded_value_original'] for _,field in language_fields]==list(family.languages) and len(language_fields)==775
            assert [field['source_field_occurrence_ordinal'] for _,field in language_fields]==list(range(775))
            all_comments=parsed['literal_inline_comments_original'];assert len(all_comments)==774
            languages=[]
            for i,field in language_fields:
                positions=[j for j,comment in enumerate(all_comments) if comment['source_scalar_field_position']==i]
                assert len(positions)<=1
                association={'source_scalar_field_position':i,'source_language_occurrence_ordinal':field['source_field_occurrence_ordinal'],'source_inline_comment_present':bool(positions)}
                if positions:
                    association['source_inline_comment_position']=positions[0]
                    assert all_comments[positions[0]]['source_field_occurrence_ordinal']==field['source_field_occurrence_ordinal']
                else:assert field['decoded_value_original']=='ak_Latn'
                languages.append(association)
            booleans=[{'source_field_position':i,'source_field_original':field} for i,field in enumerate(parsed['literal_scalar_fields_original']) if not field['source_scope_original'] and field['source_field_original']=='is_noto']
            assert len(booleans)==1 and booleans[0]['source_field_original']['decoded_value_original'] is True and family.HasField('is_noto') and family.is_noto is True
            assert booleans[0]['source_field_original']['source_lexeme_original']=='true' and booleans[0]['source_field_original']['source_storage_kind']=='textproto_boolean_literal'
            language_contexts.append({'sample_id':'gf-source-family-original-language-comment-boolean-associations-'+digest([rr,languages,booleans])[:24],
                'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],
                'original_language_to_inline_comment_associations_in_original_order':languages,
                'original_explicit_is_noto_field_occurrence':booleans[0],
                'codes_comments_and_original_absence_resolve_to_complete_source_context_fields':True,
                'original_comment_text_executed_or_missing_label_filled':False,
                'language_or_is_noto_claim_promoted_to_verified_native_glyph_coverage':False})
        else:
            assert not parsed['literal_inline_comments_original'] and not family.languages and not family.HasField('is_noto')
    assert expected_contexts==g['publisher-metadata-provenance-contexts.jsonl'] and notes==g['copyright-wording-source-contexts.jsonl'] and classifications==g['original-literal-classification-contexts.jsonl'] and repository_contexts==g['original-source-repository-scope-contexts.jsonl'] and language_contexts==g['original-language-comment-boolean-contexts.jsonl']
    add(new,{'family-profiles.jsonl':expected_profiles},'profile_id');add(mf,{'publisher-metadata-provenance-contexts.jsonl':expected_contexts})
    links=[];selected=[];seen=set();grouped=collections.defaultdict(list)
    for row,rr in unresolved:
        mention=resolve(row['original_source_font_mention_ref']);assert mention['source_name_original']==row['source_name_original'];assert mention['source_content_license']=='CC-BY-SA-4.0'
        for field in ('source_context_ref','source_article_ref','original_text_record_ref'):resolve(mention[field])
        matches=[profile for profile in expected_profiles if profile['name']==mention['source_name_original'] and profile['metadata_reference']['revision']==mention['source_revision']]
        if digest(row['original_source_font_mention_ref']) in already_resolved:continue
        if not matches:continue
        assert len(matches)==1 and mention['source_repo']=='google/fonts'
        if 'source_display_label_is_url_shaped' not in mention:
            assert row['original_source_font_mention_ref']['source_manifest']=='catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json' and not mention['source_name_original'].startswith(('fonts.google.com/specimen/','https://fonts.google.com/specimen/'))
        else:assert mention['source_display_label_is_url_shaped'] is False
        assert digest(row['original_source_font_mention_ref']) not in old_linked and digest(rr) not in seen;seen.add(digest(rr));profile=matches[0];pr=ref(new,'family-profiles.jsonl',profile,'profile_id')
        selected.append({'source_name_original':row['source_name_original'],'original_scoped_unresolved_ref':rr,'original_source_font_mention_ref':row['original_source_font_mention_ref']})
        result={'sample_id':'gf-original-font-profile-resolution-'+digest([rr,row['original_source_font_mention_ref'],pr])[:24],
            'original_scoped_unresolved_ref':rr,'original_source_font_mention_ref':row['original_source_font_mention_ref'],'original_source_context_ref':mention['source_context_ref'],
            'source_name_original':mention['source_name_original'],'source_repo':'google/fonts','source_revision':REV,'accepted_source_only_family_profile_ref':pr,
            'new_original_publisher_metadata_context_ref':by_profile[profile['name']],'original_guide_content_license':'CC-BY-SA-4.0','separate_font_metadata_license_declaration':'OFL',
            'family_specific_notice_reference':profile['family_notice_reference'],'association_type':'new_exact_same_revision_source_only_metadata_ref_for_immutable_scoped_unresolved_original_mention',
            'old_scoped_unresolved_record_or_mention_rewritten':False,'native_font_availability_or_variant_resolved':False,'guide_grant_applied_to_font_native_files':False,'human_preference_or_visual_compatibility_inferred':False}
        links.append(result);grouped[digest(mention['source_context_ref'])].append(ref(mf,'original-unresolved-profile-resolution-overlays.jsonl',result))
    assert selected==p['frozen_original_unresolved_reference_candidates'] and links==g['original-unresolved-profile-resolution-overlays.jsonl']
    indexes=[]
    for link in links:
        rr=link['original_source_context_ref'];key=digest(rr)
        if key not in grouped:continue
        refs=grouped.pop(key);indexes.append({'sample_id':'gf-original-font-context-resolution-index-'+digest([rr,refs])[:24],
            'original_source_context_ref':rr,'new_original_unresolved_resolution_refs_in_original_order':refs,'old_context_or_unresolved_state_rewritten':False})
    assert indexes==g['original-context-resolution-index-deltas.jsonl'] and len(indexes)==3 and all(len(row['new_original_unresolved_resolution_refs_in_original_order'])==1 for row in indexes)
    assert len({digest(row['original_source_context_ref']) for row in links})==3
    language_occurrences=sum(field['source_field_original']=='languages' and not field['source_scope_original'] for row in expected_contexts for field in row['literal_scalar_fields_original'])
    comments_count=sum(len(row['literal_inline_comments_original']) for row in expected_contexts)
    missing_comments=sum(not row['source_inline_comment_present'] for context in language_contexts for row in context['original_language_to_inline_comment_associations_in_original_order'])
    boolean_count=sum(type(field['decoded_value_original']) is bool for row in expected_contexts for field in row['literal_scalar_fields_original'])
    counts={'new_source_only_family_profiles':3,'new_declared_font_variants_metadata_only':sum(len(row['font_variants']) for row in expected_profiles),'new_declared_axis_ranges_metadata_only':axis_count,
        'new_publisher_metadata_provenance_contexts':len(expected_contexts),'new_literal_scalar_source_field_occurrences':scalar_count,'new_inert_publisher_source_file_mappings':mapping_count,
        'new_registry_default_override_entries':override_count,'new_original_metadata_notice_wording_contexts':len(notes),'new_exact_same_revision_old_unresolved_profile_references':len(links),
        'new_original_context_reference_index_deltas':len(indexes),'new_original_literal_classification_contexts':len(classifications),
        'new_original_extended_classification_field_occurrences':sum(len(row['original_extended_classification_field_occurrences']) for row in classifications),
        'new_original_repeated_Playfair_category_occurrences':sum(field['source_field_original']=='category' for row in expected_contexts if row['source_family_name_original']=='Playfair' for field in row['literal_scalar_fields_original'] if not field['source_scope_original']),
        'new_original_source_repository_scope_contexts':len(repository_contexts),'new_original_language_annotation_contexts':len(language_contexts),
        'new_literal_language_occurrences':language_occurrences,'new_literal_inline_language_comments':comments_count,'original_language_comment_absence_occurrences':missing_comments,'new_original_explicit_boolean_fields':boolean_count,
        'new_inert_source_archive_url_fields':archive_count,'new_inert_source_config_yaml_fields':config_count,
        'old_source_profile_resolution_manifests_frozen':7,'old_mention_resolution_edges_frozen':len(already_resolved),'old_context_resolution_indexes_frozen':old_resolution_indexes,
        'old_author_pairing_examples_frozen':6,'old_author_pairing_profile_refs_frozen':12,'original_notice_crlf_sequences_preserved':crlf_count,
        'old_source_only_parent_manifests_frozen':84,'old_source_only_family_profiles_frozen':245,'old_formal_family_profiles_frozen':334,
        'old_explicit_overlays_frozen':3,'old_original_mentions_frozen':105,'old_exact_profile_edges_frozen':67,'old_historical_scoped_unresolved_records_frozen':38,'old_context_indexes_frozen':55}
    assert block_count==26 and crlf_count==93 and 'original-pairing-unresolved-profile-resolution-overlays.jsonl' not in g
    assert counts==m['counts'] and (scalar_count,mapping_count,axis_count,override_count,len(links),len(indexes),language_occurrences,comments_count,missing_comments,boolean_count)==(914,11,6,0,3,3,775,774,1,1)
    for r in links:
        for k in ('original_scoped_unresolved_ref','original_source_font_mention_ref','original_source_context_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(r[k])
    add(mf,{'original-unresolved-profile-resolution-overlays.jsonl':links})
    for row in indexes:
        resolve(row['original_source_context_ref'])
        for rr in row['new_original_unresolved_resolution_refs_in_original_order']:resolve(rr)
    boundary_path=m['derived_payload_boundary_refinement'];assert boundary_path=='intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-payload-refinement.json'
    assert sha((ROOT/boundary_path).read_bytes())==fp['current_derived_payload_boundary_refinement_sha256'];boundary=json.loads((ROOT/boundary_path).read_bytes())
    assert boundary['plan']==m['plan'] and boundary['plan_sha256']==fp['plan_sha256'] and (boundary['source_repo'],boundary['source_revision'])==('google/fonts',REV)
    assert boundary['source_scope_qualification']==p['source_scope_qualification'] and boundary['source_scope_qualification_sha256']==fp['qualification_sha256'] and boundary['source_original_sha256']==fp['source_original_sha256']
    assert boundary['previous_maximum_new_payload_bytes']==p['maximum_new_payload_bytes']==524288 and boundary['maximum_new_derived_payload_bytes_including_profile_manifest_and_outputs']==1572864 and boundary['maximum_single_derived_file_bytes']==1048576
    assert boundary['minimum_free_bytes']==p['minimum_free_bytes']==6442450944 and boundary['pending_archive_limit_bytes']==p['pending_archive_limit_bytes']==8589934592
    assert boundary['new_source_download_bytes_authorized']==boundary['new_native_original_files_authorized']==0 and boundary['raw_material_counters_advanced'] is boundary['old_original_knowledge_or_profile_records_rewritten'] is False and boundary['model_training']=='not_performed'
    all_files=list(output.iterdir())+list((ROOT/new).parent.iterdir());assert sum(file.stat().st_size for file in all_files)<=1572864 and max(file.stat().st_size for file in all_files)<=1048576
    assert m['source_text_bytes_already_collected_and_verified']==45659 and m['new_source_download_bytes_by_this_builder']==0
    assert all(m[k] is False for k in ('old_artifacts_rewritten','raw_material_counters_advanced'))
    assert all(m[k]==0 for k in ('new_original_author_prose_samples','new_human_preference_votes','new_native_original_files','new_independent_designs_or_source_candidates','new_original_author_pairing_examples','new_author_pairing_profile_reference_edges')) and m['model_training']=='not_performed'
    return {'state':'complete_independent_source_proto_notice_profile_original_unresolved_reference_and_context_audit_passed','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),
        'source_profile_manifest':new,'source_profile_manifest_sha256':sha((ROOT/new).read_bytes()),'counts':counts,'all_rows_fields_spans_and_references_reconstructed':True,
        'independent_source_parser':'Recursive token stream/CUnescape plus official FamilyProto presence/order/variant/axis/source-file-map reconstruction; no producer, provenance helper, old profile parser or URL/native request.',
        'six_original_metadata_notice_size_git_blob_and_sha256_verified':True,'all_914_literal_scalar_fields_26_message_blocks_775_ordered_languages_774_literal_comments_original_gap_utf8_spans_absent_ak_comment_boolean_presence_and_93_notice_crlf_preserved':True,
        'all_84_old_source_profile_parents_245_families_334_formal_profiles_three_name_overlays_105_mentions_67_edges_38_old_unresolved_55_indexes_all_seven_prior_resolution_manifests_30_edges_27_context_deltas_and_12_pairing_refs_frozen':True,
        'all_26_original_knowledge_parents_85_articles_ten_modules_refinement_scripts_outputs_and_references_frozen':True,
        'all_three_new_exact_same_revision_old_mention_refs_and_three_context_deltas_reconstructed_excluding_all_30_prior_resolution_identities_and_preserving_27_old_context_delta_records':True,
        'all_six_variants_six_axes_eleven_inert_maps_three_config_paths_one_archive_two_Playfair_categories_four_classification_fields_complete_per_variant_wording_and_repository_scopes_reconstructed':True,
        'explicit_derived_payload_only_refinement_original_plan_sha_1_5_MiB_total_1_MiB_file_raw_reserve_and_zero_download_boundaries_verified':True,
        'old_unresolved_state_rewritten_or_native_font_permission_readiness_visual_preference_or_model_weights_inferred':False,
        'validator_sha256':sha(Path(__file__).read_bytes())}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);parser.add_argument('--report',type=Path);args=parser.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);result=validate(args.output)
        if args.report:
            raw=(json.dumps(result,indent=2)+'\n').encode()
            if args.report.exists():assert args.report.read_bytes()==raw
            else:args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_bytes(raw)
        print(json.dumps(result))
