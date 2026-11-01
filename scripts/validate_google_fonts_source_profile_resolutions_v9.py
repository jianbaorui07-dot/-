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
    assert p['maximum_new_download_bytes']==0 and p['new_original_small_text_bytes_already_verified']==16041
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
    assert list(prior)==[f'catalog/distilled/font-knowledge/source-only-batch-{i:03d}/manifest.json' for i in range(1,86)]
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
    assert len(old_ids)==248 and historical==m['historical_accepted_profile_producer_fingerprints_preserved']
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
    assert len(sources)==6 and sum(s['bytes'] for s in sources)==16041 and nm['inputs']==fp['source_original_sha256']=={s['path']:s['sha256'] for s in sources}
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
    assert expected_profiles==ng['family-profiles.jsonl'] and not ng['design-source-links.jsonl'];assert [r['name'] for r in expected_profiles]==['IM Fell DW Pica','IM Fell Great Primer','IM Fell English']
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
    prior_paths=[f'catalog/distilled/google-fonts-knowledge/source-profile-resolutions-{i:03d}/manifest.json' for i in (1,2,3,4,5,6,7,8)];assert list(prior_resolution_paths)==prior_paths
    already_resolved=set();old_resolution_indexes=0;old_pair_resolved=set();old_record_ids=set();prior_groups=[]
    for ordinal,(old_mf,h) in enumerate(prior_resolution_paths.items()):
        assert sha((ROOT/old_mf).read_bytes())==h;rm,rg=frozen(ROOT/old_mf);add(old_mf,rg);prior_groups.append((old_mf,rm,rg))
        for script,script_h in rm['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==script_h
        assert rm['input_fingerprint']['new_source_only_profile_manifest_sha256']==prior[rm['source_only_profile_manifest']]
        assert rm['input_fingerprint']['all_knowledge_parent_manifests']==fp['all_knowledge_parent_manifests']
        if ordinal==0:assert 'frozen_prior_source_profile_resolution_manifests' not in rm['input_fingerprint']
        else:assert rm['input_fingerprint']['frozen_prior_source_profile_resolution_manifests']=={path:prior_resolution_paths[path] for path in prior_paths[:ordinal]}
        assert (len(rg['original-unresolved-profile-resolution-overlays.jsonl']),len(rg['original-context-resolution-index-deltas.jsonl']))==((6,6),(9,9),(3,3),(3,3),(3,1),(3,3),(3,2),(3,3))[ordinal]
        for output_rows in rg.values():
            for row in output_rows:assert row['sample_id'] not in old_record_ids;old_record_ids.add(row['sample_id'])
        for row in rg['original-unresolved-profile-resolution-overlays.jsonl']:
            for field in ('original_scoped_unresolved_ref','original_source_font_mention_ref','original_source_context_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
            key=digest(row['original_source_font_mention_ref']);assert key not in already_resolved and key not in old_linked;already_resolved.add(key)
        old_resolution_indexes+=len(rg['original-context-resolution-index-deltas.jsonl'])
    assert (len(already_resolved),old_resolution_indexes)==(33,30);old_linked.update(already_resolved)
    pairing_path=p['frozen_pairing_profile_overlay_manifest'];pairing_h=p['frozen_pairing_profile_overlay_manifest_sha256'];assert sha((ROOT/pairing_path).read_bytes())==pairing_h==fp['frozen_pairing_profile_overlay_manifest_sha256'];pairing_m,pairing_g=frozen(ROOT/pairing_path);add(pairing_path,pairing_g)
    for script,h in pairing_m['input_fingerprint']['scripts'].items():assert sha((ROOT/'scripts'/script).read_bytes())==h
    assert len(pairing_g['profile-reference-overlays.jsonl'])==8 and pairing_m['counts']['existing_formal_profile_refs_frozen']==2
    for _,rm,rg in prior_groups:
        for row in rg.get('original-pairing-unresolved-profile-resolution-overlays.jsonl',[]):
            for field in ('original_scoped_pairing_unresolved_ref','original_pairing_example_ref','original_source_article_ref','original_source_heading_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(row[field])
            position=row['source_name_position_original'];assert type(position) is int;key=(digest(row['original_pairing_example_ref']),position);assert key not in old_pair_resolved;old_pair_resolved.add(key)
            assert row['new_author_pairing_example_created'] is row['human_vote_strict_preference_or_visual_compatibility_inferred'] is False
    assert len(old_pair_resolved)==2
    expected_contexts=[];by_profile={};notes=[];variant_reserved=[];scalar_count=0;mapping_count=0;axis_count=0;override_count=0;block_count=crlf_count=config_count=archive_count=0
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
        assert len(fields)==2 and all(field['source_field_original']['decoded_value_original'].startswith('© 2007 Igino Marini') for field in fields)
        assert prefix=='Copyright (c) 2010, Igino Marini (mail@iginomarini.com)' and prefix_data['notice_original_line_ending_counts']['crlf']==93
        assert not parsed['literal_inline_comments_original'] and not family.HasField('is_noto') and not family.languages and not family.stroke and not family.classifications
        notes.append({'sample_id':'gf-source-family-complete-original-metadata-variant-and-notice-date-wording-'+digest([rr,fields,prefix_data])[:24],
            'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],'original_variant_copyright_field_occurrences':fields,**prefix_data,
            'observation_type':'complete_original_2007_variant_RFN_metadata_and_2010_shared_notice_prefix_are_separate_source_claims',
            'observation':'Preserve both complete original © 2007 variant copyright/With Reserved Font Name strings and the complete original 2010 notice prefix without explicit variant RFN names. No date/case/entity/ownership repair, source-name alias, native-rights inference or restriction waiver.',
            'metadata_or_notice_rewritten':False,'entity_ownership_native_permission_or_restriction_waiver_inferred':False})
        statements=[]
        for variant,field in zip(family.fonts,fields):
            original=field['source_field_original'];value=original['decoded_value_original'];a=original['source_value_span']['unicode_start'];b=original['source_value_span']['unicode_end'];assert text[a:b]==chr(34)+value+chr(34) and value==variant.copyright
            start=a+1+value.index('With Reserved Font Name ');end=b-1;statement=text[start:end]
            assert statement=='With Reserved Font Name '+variant.full_name and variant.full_name.startswith('IM FELL ')
            statements.append({'original_variant_copyright_field_occurrence':field,'exact_metadata_variant_reserved_name_statement_original':statement,
                'source_metadata_variant_reserved_name_statement_span':span(text,start,end),'source_original_copyright_symbol_span':span(text,a+1,a+2)})
        assert [statement['exact_metadata_variant_reserved_name_statement_original'].split()[-1] for statement in statements]==['Roman','Italic']
        variant_reserved.append({'sample_id':'gf-source-family-original-complete-variant-reserved-name-statements-'+digest([rr,statements,prefix_data])[:24],
            'original_publisher_metadata_context_ref':rr,'source_family_name_original':profile['name'],
            'original_metadata_variant_reserved_name_statements_in_original_order':statements,**prefix_data,
            'reserved_name_statements_source_scope':'original_metadata_font_variant_copyright_fields',
            'adjacent_notice_prefix_absence_used_as_RFN_waiver':False,'variant_RFN_full_name_used_as_family_alias':False,
            'native_font_availability_or_legal_copyright_truth_inferred':False})
    name_boundaries=[]
    for item in p['literal_name_mismatch_boundary_evidence']:
        mention=resolve(item['original_source_font_mention_ref']);old=resolve(item['original_scoped_unresolved_ref']);metadata=item['candidate_metadata_source_reference_only']
        assert item['original_guide_name']==mention['source_name_original']==old['source_name_original']
        profile=next(row for row in expected_profiles if row['metadata_reference']==metadata);assert profile['name']==item['original_metadata_family_name'] and profile['name']!=mention['source_name_original']
        assert (item['original_guide_name'],profile['name']) in [('IM FELL DW Pica','IM Fell DW Pica'),('IM FELL Great Primer','IM Fell Great Primer')]
        assert item['literal_exact_family_name_match'] is item['case_normalization_or_alias_reference_edge_authorized'] is False
        name_boundaries.append({'sample_id':'gf-source-family-original-literal-name-mismatch-boundary-'+digest([item['original_scoped_unresolved_ref'],item['original_source_font_mention_ref'],metadata])[:24],
            **item,'literal_family_name_normalization_or_alias_edge_created':False,'source_profile_resolution_reference_created':False,
            'old_unresolved_record_or_guide_name_rewritten':False})
    assert expected_contexts==g['publisher-metadata-provenance-contexts.jsonl'] and notes==g['copyright-wording-source-contexts.jsonl'] and variant_reserved==g['original-metadata-variant-reserved-name-contexts.jsonl'] and name_boundaries==g['original-literal-name-mismatch-boundaries.jsonl']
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
    assert indexes==g['original-context-resolution-index-deltas.jsonl'] and len(indexes)==1 and len(indexes[0]['new_original_unresolved_resolution_refs_in_original_order'])==1
    assert len(links)==1 and links[0]['source_name_original']=='IM Fell English'
    assert not any(row['source_name_original'] in {'IM FELL DW Pica','IM FELL Great Primer'} for row in links)
    notice_refs=[row['family_specific_notice_reference'] for row in expected_contexts];unique_notices={row['git_blob_sha']:row for row in notice_refs}
    assert len(notice_refs)==3 and len(unique_notices)==1
    counts={'new_source_only_family_profiles':3,'new_declared_font_variants_metadata_only':sum(len(row['font_variants']) for row in expected_profiles),'new_declared_axis_ranges_metadata_only':axis_count,
        'new_publisher_metadata_provenance_contexts':len(expected_contexts),'new_literal_scalar_source_field_occurrences':scalar_count,
        'new_original_metadata_notice_wording_contexts':len(notes),'new_original_metadata_variant_reserved_name_contexts':len(variant_reserved),
        'new_original_metadata_variant_reserved_name_statements':sum(len(row['original_metadata_variant_reserved_name_statements_in_original_order']) for row in variant_reserved),
        'new_literal_name_mismatch_boundary_records_without_accepted_profile_edges':len(name_boundaries),
        'new_exact_same_revision_old_unresolved_profile_references':len(links),'new_original_context_reference_index_deltas':len(indexes),
        'original_notice_path_references_preserved':len(notice_refs),'distinct_original_notice_blobs_preserved':len(unique_notices),
        'path_scoped_notice_bytes_preserved':sum(row['bytes'] for row in notice_refs),'unique_notice_blob_bytes_preserved':sum(row['bytes'] for row in unique_notices.values()),
        'original_notice_crlf_sequences_per_path_reference':crlf_count,
        'original_notice_crlf_sequences_per_unique_blob':sum(texts[row['path']].count(chr(13)+chr(10)) for row in unique_notices.values()),
        'old_source_profile_resolution_manifests_frozen':8,'old_mention_resolution_edges_frozen':len(already_resolved),'old_context_resolution_indexes_frozen':old_resolution_indexes,
        'old_author_pairing_examples_frozen':6,'old_author_pairing_profile_refs_frozen':12,
        'old_source_only_parent_manifests_frozen':85,'old_source_only_family_profiles_frozen':248,'old_formal_family_profiles_frozen':334,
        'old_explicit_overlays_frozen':3,'old_original_mentions_frozen':105,'old_exact_profile_edges_frozen':67,'old_historical_scoped_unresolved_records_frozen':38,'old_context_indexes_frozen':55}
    assert counts==m['counts'] and (scalar_count,block_count,mapping_count,axis_count,override_count,config_count,archive_count,crlf_count)==(69,9,0,0,0,0,0,279)
    assert len(variant_reserved)==3 and len(name_boundaries)==2 and 'original-pairing-unresolved-profile-resolution-overlays.jsonl' not in g
    batch_unique={source['git_blob_sha']:source for source in sources};assert len(batch_unique)==4 and sum(row['bytes'] for row in batch_unique.values())==7137
    prior_content_sha=set()
    for path in prior:
        _,parts=frozen(ROOT/path)
        for row in parts['family-profiles.jsonl']:
            prior_content_sha.update([row['metadata_reference']['sha256'],row['family_notice_reference']['sha256']])
    new_content=[row for row in batch_unique.values() if row['sha256'] not in prior_content_sha]
    assert len(new_content)==3 and sum(row['bytes'] for row in new_content)==m['new_source_content_bytes_relative_to_prior_local_receipts']==2685
    assert m['distinct_cached_blob_bytes_in_source_batch']==7137 and m['redundantly_requested_known_notice_bytes_before_cache_adapter']==4452
    for r in links:
        for k in ('original_scoped_unresolved_ref','original_source_font_mention_ref','original_source_context_ref','accepted_source_only_family_profile_ref','new_original_publisher_metadata_context_ref'):resolve(r[k])
    add(mf,{'original-unresolved-profile-resolution-overlays.jsonl':links})
    for row in indexes:
        resolve(row['original_source_context_ref'])
        for rr in row['new_original_unresolved_resolution_refs_in_original_order']:resolve(rr)
    prior_boundaries={}
    for _,old_manifest,_ in prior_groups:
        if 'derived_payload_boundary_refinement' not in old_manifest:continue
        old_fp=old_manifest['input_fingerprint'];boundary_path=old_manifest['derived_payload_boundary_refinement'];assert boundary_path=='intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-payload-refinement.json'
        boundary_sha=sha((ROOT/boundary_path).read_bytes());assert boundary_sha==old_fp['current_derived_payload_boundary_refinement_sha256'];prior_boundaries[boundary_path]=boundary_sha;boundary=json.loads((ROOT/boundary_path).read_bytes())
        assert boundary['plan']==old_manifest['plan']=='intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-plan.json'
        assert sha((ROOT/boundary['plan']).read_bytes())==boundary['plan_sha256']==old_fp['plan_sha256'] and (boundary['source_repo'],boundary['source_revision'])==('google/fonts',REV)
        assert sha((ROOT/boundary['source_scope_qualification']).read_bytes())==boundary['source_scope_qualification_sha256']==old_fp['qualification_sha256'] and boundary['source_original_sha256']==old_fp['source_original_sha256']
        assert (boundary['previous_maximum_new_payload_bytes'],boundary['maximum_new_derived_payload_bytes_including_profile_manifest_and_outputs'],boundary['maximum_single_derived_file_bytes'],boundary['minimum_free_bytes'],boundary['pending_archive_limit_bytes'])==(524288,1572864,1048576,6442450944,8589934592)
        assert boundary['new_source_download_bytes_authorized']==boundary['new_native_original_files_authorized']==0 and boundary['old_original_knowledge_or_profile_records_rewritten'] is boundary['raw_material_counters_advanced'] is False and boundary['model_training']=='not_performed'
    assert prior_boundaries==p['required_frozen_prior_payload_boundary_refinements']==fp['frozen_prior_payload_boundary_refinements']
    assert p['maximum_new_payload_bytes']==524288 and sum(file.stat().st_size for file in list(output.iterdir())+list((ROOT/new).parent.iterdir()))<=524288
    assert 'derived_payload_boundary_refinement' not in m and 'current_derived_payload_boundary_refinement_sha256' not in fp
    assert m['source_text_bytes_already_collected_and_verified']==16041 and m['new_source_download_bytes_by_this_builder']==0
    assert all(m[k] is False for k in ('old_artifacts_rewritten','raw_material_counters_advanced'))
    assert all(m[k]==0 for k in ('new_original_author_prose_samples','new_human_preference_votes','new_native_original_files','new_independent_designs_or_source_candidates','new_original_author_pairing_examples','new_author_pairing_profile_reference_edges')) and m['model_training']=='not_performed'
    return {'state':'complete_independent_source_proto_notice_profile_original_unresolved_reference_and_context_audit_passed','manifest':mf,'manifest_sha256':sha((output/'manifest.json').read_bytes()),
        'source_profile_manifest':new,'source_profile_manifest_sha256':sha((ROOT/new).read_bytes()),'counts':counts,'all_rows_fields_spans_and_references_reconstructed':True,
        'independent_source_parser':'Recursive token stream/CUnescape plus official FamilyProto presence/order/variant/axis/source-file-map reconstruction; no producer, provenance helper, old profile parser or URL/native request.',
        'six_original_metadata_notice_size_git_blob_and_sha256_verified':True,'all_69_literal_scalar_fields_nine_messages_six_original_complete_variant_RFN_statements_copyright_symbol_utf8_spans_and_shared_notice_path_279_versus_unique_93_CRLF_preserved':True,
        'all_85_old_source_profile_parents_248_families_334_formal_profiles_three_name_overlays_105_mentions_67_edges_38_old_unresolved_55_indexes_all_eight_prior_resolution_manifests_33_edges_30_context_deltas_and_12_pairing_refs_frozen':True,
        'all_26_original_knowledge_parents_85_articles_ten_modules_refinement_scripts_outputs_and_references_frozen':True,
        'one_new_exact_IM_Fell_English_mention_ref_one_context_delta_and_two_negative_literal_case_boundaries_reconstructed_excluding_33_prior_resolved_identities_preserving_30_old_context_deltas':True,
        'all_six_variants_no_axes_maps_config_archive_registry_classification_language_or_boolean_fields_complete_2007_metadata_2010_notice_wording_and_shared_content_grains_reconstructed':True,
        'actual_prior_Noto_payload_refinement_original_plan_qualification_source_sha_and_limits_verified_current_small_batch_original_512_KiB_cap_preserved':True,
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
