#!/usr/bin/env python3
"""Independent fixed original color-font rationale, literal designer captions, source-only figures and rights."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_variation_settings as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261102-w3c-css-fonts4-color-font-intro-context-001-plan.json'
PLAN_SHA='32fb353b981845f481833ace20e736140ef774d415fa0ab3346813c8d509a8e1'
ROLES=['mandatory_whole_color_font_intrinsic_glyph_edges_and_colors_intro', 'mandatory_complete_Multicolore_caption_original_name_and_designer', 'mandatory_complete_Magical_Unicorn_caption_original_name_and_designer', 'mandatory_complete_Reem_Kufi_caption_original_names_and_designers_trailing_space', 'mandatory_whole_emoji_fixed_colors_versus_stylesheet_control_rationale', 'mandatory_whole_two_ways_font_palette_selection_and_font_palette_values_override_or_new_palette', 'mandatory_whole_indexed_geometry_lookup_multiple_palettes_font_designer_pleasing_results_rationale', 'mandatory_whole_some_formats_uncolored_outline_alongside_colored_versions']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)
















def independent_rich(raw,start):
    parts=[];events=[];pos=0
    for match in re.finditer(r'<[^>]*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)figcaption>',token);assert tag
        events.append({'event_kind':'end_tag' if tag.group(1) else 'start_tag','tag_original':'figcaption','source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events

def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_color_support_three_captions_and_palette_rationale_prepared' and type(m['color_font_intro_context_version'])is int and m['color_font_intro_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'license-context.jsonl', 'complete-source-figure-references.jsonl', 'source-WPT-reference.jsonl', 'compact-literal-markup-provenance.jsonl', 'mandatory-segment-relations.jsonl', 'document-contexts.jsonl', 'source-inactive-comment-references.jsonl', 'source-name-and-rights-scope.jsonl', 'source-occurrences.jsonl', 'existing-Color4-manifest-references.jsonl', 'primary-excluded-source-gaps.jsonl', 'LICENSE-NOTICE.txt', 'original-knowledge.jsonl'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_variation_settings_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_variation_settings_plan','frozen_variation_settings_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_variation_settings_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(64):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_color_intro.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['color_font_intro_context_version'])is int and p['color_font_intro_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
    corpus=read(ROOT/bp['frozen_original_knowledge_scope']['path']);files=dict(corpus['files']);assert len(files)==122 and corpus['original_knowledge_records']==2173;mfs=dict(am['input_fingerprint']['accepted_original_manifests']);mfs[anchor['path']]=anchor['sha256'];covered=[]
    for name,h in mfs.items():
        path=ROOT/name;assert sha(path.read_bytes())==h;old,og=grid.preceding.frozen(path);e=next(e for e in old['outputs'] if e['path']=='original-knowledge.jsonl');files[str(path.parent.relative_to(ROOT)/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':name,'source_manifest_sha256':h}
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in og['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    known=set();records=0
    for name,e in files.items():
        path=ROOT/name;oldmf=ROOT/e['source_manifest'];assert path.parent==oldmf.parent and sha(oldmf.read_bytes())==e['source_manifest_sha256'];descs=[v for v in read(oldmf)['outputs'] if v['path']==path.name];assert len(descs)==1 and all(descs[0][k]==e[k] for k in ('bytes','sha256'));values=FIRST.checked_jsonl(path,e);records+=len(values)
        for row in values:known.update(sha(v.encode()) for v in FIRST.strings(row))
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==142 and records==m['frozen_prior_original_knowledge_records_checked']==2195 and len(covered)==122
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments', 'source_envelope', 'source_complete_figures', 'source_WPT_metadata', 'source_inactive_comment_provenance', 'existing_color_original_manifest_references', 'source_name_and_rights_scope');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document']
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]








    lo=text.index('<h2 id="color-font-support">');hi=text.index('\t<pre class="propdef">',text.index('<h3 id="font-palette-prop">',lo));lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    windows=[(7541,7543),(7547,7547),(7552,7552),(7557,7557),(7560,7562),(7568,7575),(7598,7604),(7606,7608)];ss=p['mandatory_original_segments'];assert len(ss)==8 and [s['role_in_association'] for s in ss]==ROLES;units=[];seen=set()
    for s,(first,last) in zip(ss,windows):
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert (a,b)==independent_lines(first,last) and lo<a<b<hi and not any(x<b and a<y for x,y in covered) and not re.search(r'<!--|<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;plain,events=independent_rich(raw,a);rh,ph=sha(raw.encode()),sha(plain.encode());assert rh not in known and ph not in known and ph not in seen;seen.add(ph);units.append((s,raw,plain,events))
    exact_captions=['Multicolore, by Ivan Filipov','Magical Unicorn Neue Pro, by Arthur Reinders Folmer','Reem Kufi Ink, by Khaled Hosny and Santiago Orozco '];assert [u[1] for u in units[1:4]]==['\t\t<figcaption>'+c+'</figcaption>' for c in exact_captions];assert [u[2] for u in units[1:4]]==[c.rstrip() for c in exact_captions]
    required={0:['Color fonts allow for font files to describe, not just the contours describing the edges of glyphs, but also the colors present inside the glyphs.'],4:['For some uses, such as emoji, having the colors fixed in the font is appropriate. For others, there is a need to control the colors used from a stylesheet.'],5:["CSS provides two ways to do this.","The 'font-palette' property allows selecting one of several different palettes contained in the font.","The ''@font-palette-values'' rule allows overriding one or more colors from within a palette or even the creation of an entirely different palette."],6:['Many color font file formats allow colors within glyphs to be parameterized.','In these fonts, colors are referenced by index when describing the geometry of each glyph.','These indices are resolved within a current active palette using a lookup table present inside the font.','However, many fonts contain multiple palettes, each containing a set of complementary colors chosen by the font designer to provide pleasing visual results.'],7:['In addition, some color font file formats provide a regular, uncolored glyph outline as well as the colored versions.']};assert all(all(v in units[i][2] for v in values) for i,values in required.items())
    env=p['source_envelope'];assert (env['unicode_start'],env['unicode_end'])==independent_lines(7541,7608);assert len(span(env,'source_raw_envelope_sha256').encode())==2727 and sum(len(u[1].encode()) for u in units)==1365
    figures=p['source_complete_figures'];assert len(figures)==3
    for v,(first,last),fid,imgpath,height,caption,ordinal in zip(figures,[(7545,7548),(7550,7553),(7555,7558)],['multicolore','magicalunicorn','reemkufi'],['images/multicolore.png','images/please.png','./images/Reem-Kufi.png'],['178','320','99'],exact_captions,[2,3,4]):
        raw=span(v,'source_raw_figure_sha256');assert (v['unicode_start'],v['unicode_end'])==independent_lines(first,last) and raw.startswith('\t<figure id="'+fid+'">') and raw.endswith('\t</figure>') and v['source_figure_id_original']==fid and v['mandatory_caption_source_segment_ordinal']==ordinal and type(v['mandatory_caption_source_segment_ordinal'])is int and v['source_caption_inner_text_original']==caption and v['source_caption_and_wrapper_exact_not_visual_review'] is True;img=re.search(r'<img\s+src="([^"]+)" width="([^"]+)" height="([^"]+)" alt="([^"]+)">',raw);assert img and list(img.groups())==[imgpath,'800',height,'an example multicolored font'] and v['source_image_attributes_in_original_order']==[list(x) for x in zip(['src','width','height','alt'],img.groups())];assert '\t\t<figcaption>'+caption+'</figcaption>' in raw
    w=p['source_WPT_metadata'];assert (w['unicode_start'],w['unicode_end'])==independent_lines(7564,7566) and span(w,'source_raw_WPT_sha256')=='\t<wpt>\n\t\tfont-colorization.html\n\t</wpt>' and w['source_WPT_paths_in_original_order']==['font-colorization.html']
    comments=p['source_inactive_comment_provenance'];assert len(comments)==2
    for v,(first,last),kind in zip(comments,[(7577,7586),(7588,7593)],['inactive_ASCII_heading_banner','inactive_implementation_issue_reference']):
        raw=span(v,'source_raw_inactive_comment_sha256');assert (v['unicode_start'],v['unicode_end'])==independent_lines(first,last) and raw.startswith('<!--') and raw.endswith('-->') and v['comment_kind']==kind and v['active_training_prose'] is False and not any(s['unicode_start']<v['unicode_end'] and v['unicode_start']<s['unicode_end'] for s in ss)
    refs=p['existing_color_original_manifest_references'];assert len(refs)==6 and {v['manifest'] for v in refs}=={name for name in mfs if name.startswith('catalog/distilled/w3c-css-color4/')}
    for v in refs:
        cm,cg=grid.preceding.frozen(ROOT/v['manifest']);assert sha((ROOT/v['manifest']).read_bytes())==v['manifest_sha256']==mfs[v['manifest']] and type(v['existing_original_knowledge_records'])is int and v['existing_original_knowledge_records']==len(cg['original-knowledge.jsonl']) and v['reference_not_new_sample_colour_palette_font_or_native_asset'] is True
    rights=p['source_name_and_rights_scope'];assert type(rights['new_native_fonts_images_RGB_values_colour_palettes_canonical_designers_or_human_votes'])is int and rights['new_native_fonts_images_RGB_values_colour_palettes_canonical_designers_or_human_votes']==0 and all(rights[k] is True for k in ('source_font_and_designer_strings_are_literal_caption_attributions_not_canonical_identity_links','native_font_and_image_permissions_or_bytes_not_verified','source_designer_pleasing_visual_results_statement_not_new_preference_vote_or_visual_proof','source_captions_trailing_space_names_and_distinct_relative_image_paths_not_normalized'))
    assert not re.search(r'#[0-9a-fA-F]{3,8}\b|(?:oklch|oklab|rgb|color)\(',''.join(u[1] for u in units))
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    kid='w3c-fonts4-color-intro-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-color-intro-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible eight-segment original color-font/design rationale association: full contours-and-colors intro, all three complete literal font/designer captions, fixed emoji versus stylesheet-control paragraph, both palette selection and override/new-palette mechanisms, whole indexed geometry/current lookup/multiple designer complementary palettes paragraph and whole some-formats uncolored-outline caveat. Original names/path spelling/case/Reem caption trailing space/raw source kept. Strip only actual figcaption tags inertly, decode references and collapse whitespace for derived text. Three whole figure envelopes/images/WPT1path/two inactive comments are provenance only; raw retained once across source segments and nine primary prefix/gap/suffix records, never fetched/executed/rendered. Source pleasing-results statement is not a new preference vote/visual proof. Font/designer names are literal source strings, not canonical identities or native rights evidence. Six old Color4 manifests referenced and full original corpus checked, no copied/recounted colour/RGB/palette samples. Prior quotation holds/unresolved source scopes remain.','knowledge_kind':'complete_original_Fonts_color_support_three_designer_captions_and_palette_design_rationale_context','source_prose_rewritten':False,'source_font_or_designer_names_fuzzy_joined_or_trailing_space_or_qualifiers_repaired':False,'source_images_fonts_WPT_comments_or_instructions_executed_fetched_or_rendered':False,'source_designer_pleasing_claim_newly_empirically_visually_or_browser_verified':False,'source_figures_captions_names_or_relations_are_independent_samples_native_assets_or_canonical_designers':False,'old_Color4_samples_copied_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    figures=[{'knowledge_sample_id':kid,**v,'source_raw_figure_content_retained_in_segments_and_primary_gaps_not_duplicated_here':True,'source_figure_not_independent_design_or_native_font_image_acceptance':True} for v in p['source_complete_figures']];rights=[{'knowledge_sample_id':kid,**p['source_name_and_rights_scope']}];refs=[{'knowledge_sample_id':kid,**v} for v in p['existing_color_original_manifest_references']]
    boundaries=[p['source_envelope']['unicode_start'],*[s['unicode_end'] for s in p['mandatory_original_segments']]];ends=[*[s['unicode_start'] for s in p['mandatory_original_segments']],p['source_envelope']['unicode_end']];gaps=[]
    for i,(a,b) in enumerate(zip(boundaries,ends),1):
        raw=text[a:b];gaps.append({'primary_source_gap_ordinal':i,'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'source_raw_gap_original':raw,'source_raw_gap_sha256':sha(raw.encode()),'training_prose':False,'source_native_resources_WPT_comments_and_instructions_executed_fetched_or_rendered':False})
    gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_figure_wrappers_WPT_comments_heading_raw_once_here_and_selected_captions':True}]
    wpt=[{'knowledge_sample_id':kid,**p['source_WPT_metadata'],'primary_source_gap_ordinal':next(v['primary_source_gap_ordinal'] for v in gaps if v['unicode_start']<=p['source_WPT_metadata']['unicode_start']<p['source_WPT_metadata']['unicode_end']<=v['unicode_end']),'raw_content_duplicated_in_this_reference':False,'source_WPT_paths_are_provenance_not_tests_executed':True}];comments=[{'knowledge_sample_id':kid,**v,'primary_source_gap_ordinal':next(g['primary_source_gap_ordinal'] for g in gaps if g['unicode_start']<=v['unicode_start']<v['unicode_end']<=g['unicode_end']),'raw_content_duplicated_in_this_reference':False} for v in p['source_inactive_comment_provenance']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];compact_markup=[{'knowledge_sample_id':kid,'event_columns':columns,'source_occurrence_event_groups_in_original_order':markup,'source_figcaption_tags_inert_not_native_images_or_identity_links':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts color-font support/design rationale.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:eight complete original prose/caption spans linked as one unit, all contour/color/fixed-emoji-versus-style/two-control-mechanisms/indexed-geometry-lookup/designer-complementary-palette/some-formats-uncolored-outline conditions retained. All three font/designer caption names and Reem trailing space/raw paths preserved, only figcaption tags stripped inertly/references decoded/derived whitespace collapsed. Complete figure wrappers/image attributes/WPT1path/two inactive comments source provenance only, raw once in selected segments and primary gaps, not native rights/identity/visual proof or execution. Existing six Color4 manifests/full corpus checked, no copied/recounted colours/palettes/votes. Prior quote holds/unresolved scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-figure-references.jsonl':figures,'source-name-and-rights-scope.jsonl':rights,'existing-Color4-manifest-references.jsonl':refs,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-WPT-reference.jsonl':wpt,'source-inactive-comment-references.jsonl':comments,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':8,'new_original_source_occurrences':8,'new_original_document_contexts':1,'whole_source_figures_with_original_designer_captions_reference_only':3,'original_image_attributes_reference_only':12,'existing_Color4_manifest_references_not_new_samples':6,'source_WPT_paths_not_tests_executed':1,'inactive_comments_outside_training':2,'literal_original_markup_events':sum(len(u[3]) for u in units),'compact_markup_occurrence_groups_not_new_samples':len(markup),'primary_excluded_source_prefix_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_figure_designer_font_palette_or_RGB_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_color_support_three_literal_designer_captions_full_palette_rationale_source_figures_comments_colour_reuse_rights_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'all_eight_complete_contour_caption_emoji_two_controls_indexed_designer_palette_some_outline_segments_verified':True,'three_whole_figures_all12image_attributes_three_caption_names_and_Reem_trailing_space_preserved':True,'all_nine_primary_gaps_reconstruct_whole_envelope_WPT1path_and_two_inactive_comments_outside_training':True,'six_existing_Color4_manifests_referenced_not_copied_recounted_new_RGB_or_palette':True,'literal_names_not_canonical_identity_native_rights_or_pleasing_visual_preference_proof':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'whole_Fonts_document_and_continuous_task_remain_open':True,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_variation_settings.py':sha((ROOT/'scripts/validate_w3c_css_fonts_variation_settings.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'state':v['state'],'manifest_sha256':v['manifest_sha256'],'counts':v['counts_checked']}))
