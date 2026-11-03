#!/usr/bin/env python3
"""Independent complete five-value palette definition, fallback, interpolation, background and original odd quotes."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re

import validate_w3c_css_fonts_color_intro as prior
import validate_w3c_css_text_source_association as heading_source
import validate_w3c_css_grid_original as grid

ROOT=Path(__file__).resolve().parents[1]
FIRST=grid.preceding.prior_context.earlier.first
PLAN='intake/discovery/20261103-w3c-css-fonts4-palette-values-context-001-plan.json'
PLAN_SHA='220fe42fedd1032deaed621cf5250bb5d7619e6d8cfd9329706c10d57984a0e4'
ROLES=['mandatory_whole_palette_mix_function_definition_intro', 'mandatory_whole_five_value_palette_DL_normal_color_scheme_foreground_examples_light_dark_metadata_fallback_identifier_dashed_ident_recursive_one_or_more_mix_matching_indices_color_mix_percentages', 'mandatory_whole_light_dark_names_describe_background_not_palette_colors_note']
LITERALS=['<<color-mix()>>', '<<dashed-ident>>', '<<palette-identifier>>', '<<palette-mix()>>']
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=FIRST.unique)
def code(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(v):return grid.digest(v)
















def independent_rich(raw,start):
    parts=[];events=[];pos=0
    allowed={**{name:[[]] for name in ('dt','dd','code','strong','i')},'dfn':[[],[('type',None)]],'dl':[[('dfn-for','font-palette'),('dfn-type','value')]],'div':[[('class','example'),('id',name)] for name in ('ex-FFFF-means-color','ex-normal-is-index-0')]}
    for match in re.finditer(r'<<[^<>]+>>|<(?:"[^"]*"|[^>"])*>|[^<]+|<',raw):
        assert match.start()==pos;pos=match.end();token=match.group()
        if token.startswith('<<'):assert token in LITERALS;parts.append(token);continue
        if not token.startswith('<'):parts.append(html.unescape(token));continue
        tag=re.fullmatch(r'<(/?)(dl|dt|dd|dfn|code|div|strong|i)((?:"[^"]*"|[^>"])*?)>',token);assert tag;closing,name,attributes=tag.groups();attrs=[]
        if closing:assert not attributes and name in ('dfn','dl','div','code','strong','i')
        else:
            end=0
            for a in re.finditer(r'\s+([a-z-]+)(?:=(?:"([^"]*)"|([a-z-]+)))?',attributes):
                assert a.start()==end;end=a.end();value=a.group(2) if a.group(2)is not None else a.group(3);attrs.append((a.group(1),html.unescape(value) if value is not None else None))
            assert end==len(attributes) and attrs in allowed[name]
        events.append({'event_kind':'end_tag' if closing else 'start_tag','tag_original':name,'source_token_original':token,'source_unicode_start':start+match.start(),'source_unicode_end':start+match.end(),'source_attributes_as_inert_data':[list(v) for v in attrs]})
    assert pos==len(raw);return ' '.join(''.join(parts).split()),events

def validate(output,verified=None):
    output=output.resolve();mf=output/'manifest.json';verified={} if verified is None else verified;m,g=grid.preceding.frozen(mf);fp=m['input_fingerprint'];assert m['plan']==PLAN and sha((ROOT/PLAN).read_bytes())==PLAN_SHA==fp['plan_sha256'];p=read(ROOT/PLAN)
    assert m['state']=='complete_original_Fonts_five_palette_values_all_conditions_and_background_note_prepared' and type(m['palette_values_context_version'])is int and m['palette_values_context_version']==1 and m['training_prose_payload_files']==['original-knowledge.jsonl']
    assert set(g)=={'license-context.jsonl', 'existing-Color4-manifest-references.jsonl', 'complete-source-inline-example-references.jsonl', 'mandatory-segment-relations.jsonl', 'complete-source-DL-reference.jsonl', 'original-knowledge.jsonl', 'source-grammar-reference.jsonl', 'compact-literal-markup-provenance.jsonl', 'source-WPT-references.jsonl', 'existing-palette-rationale-reference.jsonl', 'source-odd-quote-scope.jsonl', 'LICENSE-NOTICE.txt', 'document-contexts.jsonl', 'primary-excluded-source-gaps.jsonl', 'source-property-reference.jsonl', 'source-occurrences.jsonl'}
    assert set(fp)=={'plan_sha256','qualified_source_scope_sha256','frozen_color_font_intro_plan_sha256','execution_anchor_manifest_sha256','accepted_original_manifests','scripts'}
    for key,fk in [('source_scope_qualification','qualified_source_scope_sha256'),('frozen_color_font_intro_plan','frozen_color_font_intro_plan_sha256'),('execution_anchor_manifest','execution_anchor_manifest_sha256')]:
        e=p[key];assert sha((ROOT/e['path']).read_bytes())==e['sha256']==fp[fk]
    anchor=p['execution_anchor_manifest'];av=prior.validate((ROOT/anchor['path']).parent,verified);assert av['manifest_sha256']==anchor['sha256'];am,ag=grid.preceding.frozen(ROOT/anchor['path']);base=p['frozen_color_font_intro_plan'];assert am['plan']==base['path'] and am['input_fingerprint']['plan_sha256']==base['sha256'];bp=read(ROOT/base['path'])
    for _ in range(64):
        if 'shared_git_document_licence_evidence' in bp:break
        links=[v for k,v in bp.items() if k.startswith('frozen_') and k.endswith('_plan')];assert len(links)==1;e=links[0];assert sha((ROOT/e['path']).read_bytes())==e['sha256'];bp=read(ROOT/e['path'])
    assert 'shared_git_document_licence_evidence' in bp and set(fp['scripts'])=={'distill_w3c_css_fonts_palette_values.py',*am['input_fingerprint']['scripts']}
    for name,h in fp['scripts'].items():assert Path(name).name==name and sha((ROOT/'scripts'/name).read_bytes())==h
    parent=read(ROOT/p['preceding_iteration']);assert parent['manifest']==anchor['path'] and parent['independent_validation']['manifest_sha256']==anchor['sha256'] and parent['next_work']['plan']==PLAN and parent['next_work']['plan_sha256']==PLAN_SHA
    assert (m['source_repo'],m['source_revision'],m['document_path'],m['data_license'])==(p['repo'],p['revision'],p['document_path'],p['data_license'])==(bp['repo'],bp['revision'],bp['document_path'],bp['data_license']) and p['source_document']==bp['source_document']
    assert type(p['palette_values_context_version'])is int and p['palette_values_context_version']==1 and (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])==(0,65536,6442450944,8589934592)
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
    assert mfs==fp['accepted_original_manifests'] and len(files)==m['frozen_prior_original_knowledge_files_checked']==143 and records==m['frozen_prior_original_knowledge_records_checked']==2196 and len(covered)==130
    doc=(ROOT/bp['cache']/bp['source_document']['git_blob_sha']).read_bytes();text=doc.decode();e=p['source_document'];assert (len(doc),sha(doc),hashlib.sha1(b'blob '+str(len(doc)).encode()+b'\0'+doc).hexdigest())==(e['bytes'],e['sha256'],e['git_blob_sha'])
    q=read(ROOT/p['source_scope_qualification']['path']);keys=('mandatory_original_segments', 'source_envelope', 'source_complete_value_DL', 'source_property_definition', 'source_grammar_metadata', 'source_WPT_blocks', 'source_inline_examples', 'source_literal_type_tokens', 'existing_color_original_manifest_references', 'existing_palette_rationale_reference', 'source_raw_odd_quote_scope');assert all(q[k]==p[k] for k in keys) and q['whole_Fonts_document_or_continuous_task_completed'] is False and q['source_document']==p['source_document'] and p['source_literal_type_tokens']==LITERALS
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end'];assert type(a)is type(b)is int and a<b and sha(text[a:b].encode())==s[key] and (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)==(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']);return text[a:b]








    lo=text.index('<h3 id="font-palette-prop">');hi=text.index('\t<div class="example" id="ex-dark-mode-palette">',lo);lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    def independent_lines(first,last):return offsets[first-1],offsets[last]-1
    windows=[(7677,7677),(7684,7750),(7758,7759)];ss=p['mandatory_original_segments'];assert len(ss)==3 and [s['role_in_association'] for s in ss]==ROLES;units=[];seen=set()
    for s,(first,last) in zip(ss,windows):
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256');assert (a,b)==independent_lines(first,last) and lo<a<b<hi and not any(x<b and a<y for x,y in covered) and not re.search(r'<!--|<(script|style|pre|wpt|object|img)\b',raw,re.I) and heading_source.independent_heading_chain(text,a)==s['section_heading_chain_original'] and s['section_informative_marker_original'] is None;plain,events=independent_rich(raw,a);rh,ph=sha(raw.encode()),sha(plain.encode());assert rh not in known and ph not in known and ph not in seen;seen.add(ph);units.append((s,raw,plain,events))
    assert units[0][2]=='With the palette-mix() function defined as follows:';plain=units[1][2]
    required=["If the 'color-scheme' property is set to a value other than ''color-scheme/normal''',",'user-agents should select the first light or dark palette as appropriate.','Otherwise, user-agents display the color font with the default palette or default glyph colorisation.',"User-agents should take the computed value of the 'color' property into consideration when a color font format requires use of the foreground color",'color index 0xFFFF should be rendered according the',"usually means rendering the font with the palette in the font at index 0.",'on a light (close to white) background.','on a dark (close to black) background.','the first available palette in the font file marked this way.','If the font file format does not account for this metadata, or no palette in the font is marked this way,',"If no applicable ''@font-palette-values'' rule is present, this value behaves as ''font-palette/normal''.",'<<palette-identifier>> is parsed as a <<dashed-ident>>.','be a reference to an existing palette already present in the font,','be a modification of an existing palette already present in the font,','or be an entirely new palette.','one or more palette values,','or by another <<palette-mix()>> value.','The glyphs of the font must be rendered with a palette that is created by interpolating, per [[css-color-4#interpolation]], for each palette color index, between the matching color indices of the list of palettes specified as arguments, recursively resolving <<palette-mix()>> functions if needed.','For each palette color, the interpolation follows the rules of the <<color-mix()>> function.','Percentages are normalized according to [[css-color-5#color-mix-percent-norm]].'];assert all(v in plain for v in required);assert plain.count('the first available palette in the font file marked this way.')==2 and plain.count('If the font file format does not account for this metadata, or no palette in the font is marked this way,')==2;assert units[2][2]=="Note: The names ''font-palette/light''' and ''font-palette/dark'' describe the background the color palette is usable on, not the colors in the color palette themselves."
    dl=p['source_complete_value_DL'];assert (dl['unicode_start'],dl['unicode_end'])==independent_lines(7684,7750) and span(dl,'source_raw_DL_sha256')==units[1][1] and type(dl['source_explicit_dt_dd_end_tag_count'])is int and dl['source_explicit_dt_dd_end_tag_count']==units[1][1].count('</dt>')+units[1][1].count('</dd>')==0 and dl['source_implicit_end_tags_repaired'] is False;members=dl['source_members_in_original_order'];assert len(members)==5
    for i,(v,(first,last),label) in enumerate(zip(members,[(7685,7697),(7699,7707),(7709,7717),(7719,7731),(7733,7749)],['normal','light','dark','<<palette-identifier>>','<<palette-mix()>>']),1):
        token=span(v,'source_raw_member_sha256');assert (v['unicode_start'],v['unicode_end'])==independent_lines(first,last) and v['source_value_label_original']==label and type(v['source_member_ordinal'])is int and v['source_member_ordinal']==i and v['member_not_independent_training_sample'] is True and token.startswith('\t\t<dt><dfn')
    env=p['source_envelope'];assert (env['unicode_start'],env['unicode_end'])==independent_lines(7610,7759) and len(span(env,'source_raw_envelope_sha256').encode())==5523 and sum(len(u[1].encode()) for u in units)==3418
    prop=p['source_property_definition'];assert (prop['unicode_start'],prop['unicode_end'])==independent_lines(7610,7620);rp=span(prop,'source_raw_property_definition_sha256');fields=[];cont=[]
    for i,line in enumerate(rp.splitlines(),1):
        match=re.fullmatch(r'\t([^:\t]+):([\s\S]*)',line)
        if match:fields.append({'source_field_name_original':match.group(1),'source_value_after_colon_original':match.group(2),'ordinal_line_in_original_block':i})
        elif line.startswith('\t\t'):cont.append({'ordinal_line_in_original_block':i,'source_line_original':line})
    assert fields==prop['source_property_fields_in_original_order'] and [v['source_field_name_original'] for v in fields]==['Name','Value','Initial','Applies to','Inherited','Percentages','Computed value','Animation type'] and fields[0]['source_value_after_colon_original']==' font-palette' and fields[5]['source_value_after_colon_original']==' N/a' and cont==prop['source_unkeyed_continuation_lines_original']==[{'ordinal_line_in_original_block':9,'source_line_original':'\t\t<<palette-mix()>> must be simplified to a single keyword or identifier if resulting palette is equivalent.'}]
    grammar=p['source_grammar_metadata'];assert (grammar['unicode_start'],grammar['unicode_end'])==independent_lines(7679,7682);rg=span(grammar,'source_raw_grammar_sha256');assert '<l><<palette-mix()>></l>' in rg and '[ <<\'font-palette\'>> && <<percentage [0,100]>>? ]# )' in rg
    wpts=p['source_WPT_blocks'];assert len(wpts)==2
    for w,(first,last),count in zip(wpts,[(7622,7675),(7752,7756)],[52,3]):
        rw=span(w,'source_raw_WPT_sha256');assert (w['unicode_start'],w['unicode_end'])==independent_lines(first,last) and [v.strip() for v in rw.splitlines()[1:-1]]==w['source_WPT_paths_in_original_order'] and len(w['source_WPT_paths_in_original_order'])==count
    examples=p['source_inline_examples'];assert len(examples)==2
    for v,line,eid in zip(examples,[7695,7697],['ex-FFFF-means-color','ex-normal-is-index-0']):
        token=span(v,'source_raw_example_sha256');assert (v['unicode_start'],v['unicode_end'])==independent_lines(line,line) and token in units[1][1] and v['source_inline_example_id_original']==eid and type(v['mandatory_source_segment_ordinal'])is int and v['mandatory_source_segment_ordinal']==2 and v['example_not_independent_font_native_asset_or_browser_proof'] is True
    refs=p['existing_color_original_manifest_references'];assert len(refs)==6 and {v['manifest'] for v in refs}=={name for name in mfs if name.startswith('catalog/distilled/w3c-css-color4/')}
    for v in refs:
        cm,cg=grid.preceding.frozen(ROOT/v['manifest']);assert sha((ROOT/v['manifest']).read_bytes())==v['manifest_sha256']==mfs[v['manifest']] and type(v['existing_original_knowledge_records'])is int and v['existing_original_knowledge_records']==len(cg['original-knowledge.jsonl']) and v['reference_not_new_sample_colour_palette_font_or_native_asset'] is True
    ref=p['existing_palette_rationale_reference'];om,og=grid.preceding.frozen(ROOT/ref['manifest']);assert ref['manifest'] in mfs and sha((ROOT/ref['manifest']).read_bytes())==ref['manifest_sha256'] and og['original-knowledge.jsonl'][0]['sample_id']==ref['knowledge_sample_id'] and ref['existing_eight_segment_rationale_referenced_not_copied_or_recounted'] is True
    odd=p['source_raw_odd_quote_scope'];assert [odd[k] for k in ('source_color_scheme_normal_token_original','source_background_note_light_token_original')]==["''color-scheme/normal'''","''font-palette/light'''"] and odd['source_odd_quotes_repaired_or_formal_CSS_browser_behavior_verified'] is False
    notices={name:(ROOT/e['cache']/e['git_blob_sha']).read_bytes() for name,e in bp['shared_git_document_licence_evidence'].items()};assert b'All documents in this Repository are licensed by contributors' in notices['LICENSE.md']
    kid='w3c-fonts4-palette-values-'+digest([p['repo'],p['revision'],p['document_path'],[(s['role_in_association'],sha(raw.encode())) for s,raw,_,_ in units]]);occurrences=[];segments=[];markup=[];columns=['event_kind','tag_original','source_token_original','source_unicode_start','source_unicode_end','source_attributes_as_inert_data']
    for i,(s,raw,plain,events) in enumerate(units,1):
        oid='w3c-fonts4-palette-values-occurrence-'+digest([kid,i,s]);selector={k:v for k,v in s.items() if k not in ('role_in_association','source_segment_kind','section_heading_chain_original','section_informative_marker_original')};occurrences.append({'occurrence_id':oid,'knowledge_sample_id':kid,'ordinal_in_accepted_plan':i,'source_selector_original':selector});segments.append({'source_occurrence_id':oid,'ordinal_in_association':i,'source_raw_segment_sha256':sha(raw.encode()),'source_segment_is_independent_training_sample':False});markup.append([oid,[[event[key] for key in columns] for event in events]])
    knowledge=[{'sample_id':kid,'mandatory_complete_original_segments':[{'role_in_association':s['role_in_association'],'source_raw_segment_original':raw,'source_raw_segment_sha256':sha(raw.encode()),'derived_plain_text':plain} for s,raw,plain,_ in units],'plaintext_transformation':'One indivisible three-span original palette function-intro/full five-value DL/background-names note association. Preserve all conditional color-scheme/normal/default/foreground-color/COLR0xFFFF/usuallyCPALindex0 clauses and complete inline examples; light/dark first marked applicable-background metadata and no-format/no-mark fallback; identifier absent-rule fallback/dashed-ident/reference-modify-new note; one-or-more recursively resolved palette-mix/matching color indices/CSSColor4/color-mix/percentage-normalization references. Source extra apostrophes in normal/color-scheme and light/background tokens, implicit dt/dd ends, literals/order/raw bytes stay exact; no repair or current formal/browser behavior inference. Protect literal type tokens at original offsets; strip actual tags inertly/decode references/collapse derived whitespace. Eight property fields plus full computed-equivalence continuation, grammar and both WPT52+3path blocks raw once in four primary gaps outside training/not executed. Six old Color4 manifests and old eight-span palette rationale referenced only, not copied/regenerated/recounted. No native font/image/palette/RGB/vote/visual/model evidence inferred; prior quotes/unresolved scopes remain.','knowledge_kind':'complete_original_Fonts_five_palette_values_all_fallback_interpolation_conditions_and_background_name_note_context','source_prose_rewritten':False,'source_odd_apostrophes_implicit_tags_one_or_more_or_fallback_qualifiers_repaired':False,'source_WPT_grammar_comments_or_instructions_executed_fetched_or_rendered':False,'source_color_interpolation_or_palette_behavior_newly_empirically_visually_or_browser_verified':False,'source_DL_members_inline_examples_keywords_or_references_are_independent_samples_or_native_assets':False,'old_colour_or_palette_rationale_copied_regenerated_or_recounted':False,'human_preference_vote':False,'universal_aesthetic_rule':False}]
    contexts=[{'knowledge_sample_id':kid,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'source_document':p['source_document'],**{k:bp[k] for k in ('document_title_original','document_status_original','work_status_original','document_editor_lines_original','document_former_editor_lines_original','document_at_risk_lines_original')},'source_envelope_original':p['source_envelope'],'source_heading_chains_retained_in_accepted_plan':True,'occurrence_flags_shared_by_all_plan_ordinals':{'full_source_selector_and_headings_fixed_by_plan_fingerprint':True,'source_bytes_or_whitespace_rewritten':False},'per_unit_human_authorship_or_formal_approval_verified':False,'whole_Fonts_document_or_continuous_task_completed':False}]
    dl=[{'knowledge_sample_id':kid,**p['source_complete_value_DL'],'source_DL_raw_contents_kept_once_in_original_knowledge_not_duplicated_here':True}];examples=[{'knowledge_sample_id':kid,**v,'source_raw_example_kept_once_in_full_DL_not_duplicated_here':True} for v in p['source_inline_examples']];odd=[{'knowledge_sample_id':kid,**p['source_raw_odd_quote_scope']}];refs=[{'knowledge_sample_id':kid,**v} for v in p['existing_color_original_manifest_references']];rationale=[{'knowledge_sample_id':kid,**p['existing_palette_rationale_reference'],'reference_not_new_original_sample_or_native_asset':True}]
    boundaries=[p['source_envelope']['unicode_start'],*[s['unicode_end'] for s in p['mandatory_original_segments']]];ends=[*[s['unicode_start'] for s in p['mandatory_original_segments']],p['source_envelope']['unicode_end']];gaps=[]
    for i,(a,b) in enumerate(zip(boundaries,ends),1):
        raw=text[a:b];gaps.append({'primary_source_gap_ordinal':i,'unicode_start':a,'unicode_end':b,'utf8_byte_start':len(text[:a].encode()),'utf8_byte_end':len(text[:b].encode()),'source_raw_gap_original':raw,'source_raw_gap_sha256':sha(raw.encode()),'training_prose':False,'source_grammar_WPT_and_instructions_executed_fetched_or_rendered':False})
    gc=list(gaps[0]);primary_gaps=[{'knowledge_sample_id':kid,'gap_columns':gc,'source_gap_rows_in_original_order':[[v[k] for k in gc] for v in gaps],'complete_property_continuation_grammar_and_WPT_raw_once_here':True}]
    def gap_ordinal(v):return next(g['primary_source_gap_ordinal'] for g in gaps if g['unicode_start']<=v['unicode_start']<v['unicode_end']<=g['unicode_end'])
    prop=[{'knowledge_sample_id':kid,**p['source_property_definition'],'primary_source_gap_ordinal':gap_ordinal(p['source_property_definition']),'source_raw_definition_and_continuation_only_in_primary_gap':True,'source_property_fields_not_training_prose':True}];grammar=[{'knowledge_sample_id':kid,**p['source_grammar_metadata'],'primary_source_gap_ordinal':gap_ordinal(p['source_grammar_metadata']),'source_raw_grammar_only_in_primary_gap_not_training_or_executed':True}];wpts=[{'knowledge_sample_id':kid,**v,'primary_source_gap_ordinal':gap_ordinal(v),'raw_content_duplicated_in_this_reference':False,'source_WPT_paths_are_provenance_not_tests_executed':True} for v in p['source_WPT_blocks']]
    sc=list(segments[0]);compact_segments=[{'knowledge_sample_id':kid,'segment_columns':sc,'source_segment_rows_in_association_order':[[v[k] for k in sc] for v in segments],'role_resolved_losslessly_by_association_ordinal_into_knowledge_and_accepted_plan':True}];token_columns=columns[:3]+columns[5:];dictionary=[];ordinals={};event_groups=[]
    for oid,event_rows in markup:
        references=[]
        for row in event_rows:
            token=row[:3]+row[5:];key=code(token)
            if key not in ordinals:ordinals[key]=len(dictionary)+1;dictionary.append(token)
            references.append([ordinals[key],row[3],row[4]])
        event_groups.append([oid,references])
    compact_markup=[{'knowledge_sample_id':kid,'token_dictionary_columns':token_columns,'source_token_dictionary_in_first_occurrence_order':dictionary,'event_reference_columns':['source_token_ordinal','source_unicode_start','source_unicode_end'],'source_occurrence_event_reference_groups_in_original_order':event_groups,'lossless_reconstruction_event_columns':columns,'literal_types_boolean_attributes_implicit_dt_dd_and_extra_apostrophes_not_repaired':True}]
    original_notice=notices['LICENSE.md'].decode();official=(ROOT/bp['full_notice']['cache']).read_text();assert sha(official.encode())==bp['full_notice']['sha256']
    notice=('Unchanged complete original CSS Fonts five palette values and background note.\nSource: https://github.com/'+p['repo']+'/blob/'+p['revision']+'/'+p['document_path']+'\nOriginal Title: CSS Fonts Module Level 4; Status: ED; Work Status: Revising.\nDerivative changes:three complete spans form one unit; full5value DL/all normal-color-scheme-default-foreground examples/first marked background palette and absent metadata fallback/identifier fallback-dashed-name-reference-modify-new/one-or-more recursive matching-index interpolation/color-mix/percentage references/background names note retained. Source extra apostrophes/implicitdt-dd/literals/raw bytes preserved without repair or formal browser proof; tags stripped inertly/references decoded/derived whitespace collapsed. Eight property fields/full computed-equivalence continuation/grammar/bothWPT55paths raw once in primary gaps outside training/not executed. Six Color4 manifests and one old full palette rationale referenced only, not regenerated/copied/recounted. No new RGB/palette/native fonts/images/votes/visual/model proof. Prior quote holds/unresolved scopes remain. Only standalone repository notice line-end whitespace normalized; exact notice retained in license-context.jsonl.\n\nOriginal repository document notice:\n'+'\n'.join(v.rstrip() for v in original_notice.splitlines())+'\n\nFull official Software and Document NOTICE (2023):\n'+official)
    licence=[{'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'document_data_licence':p['data_license'],'repository_original_notice_text':original_notice,'official_legal_source':bp['legal_grant_source'],'full_original_NOTICE_sha256':bp['full_notice']['sha256'],'distributable_notice_path':'LICENSE-NOTICE.txt','distributable_notice_sha256':sha(notice.encode()),'explicit_all_documents_grant_applied_to_original_selected_prose_and_syntax_provenance':True,'original_repo_notice_full_NOTICE_and_derivative_statement_retained':True,'native_fonts_images_external_quotes_or_embedded_program_permissions_inferred':False,'source_editor_contact_or_issue_instructions_executed':False}]
    groups={'original-knowledge.jsonl':knowledge,'source-occurrences.jsonl':occurrences,'document-contexts.jsonl':contexts,'mandatory-segment-relations.jsonl':compact_segments,'complete-source-DL-reference.jsonl':dl,'complete-source-inline-example-references.jsonl':examples,'source-odd-quote-scope.jsonl':odd,'existing-Color4-manifest-references.jsonl':refs,'existing-palette-rationale-reference.jsonl':rationale,'primary-excluded-source-gaps.jsonl':primary_gaps,'source-property-reference.jsonl':prop,'source-grammar-reference.jsonl':grammar,'source-WPT-references.jsonl':wpts,'compact-literal-markup-provenance.jsonl':compact_markup,'license-context.jsonl':licence}
    counts={'new_unique_original_knowledge_associations':1,'mandatory_original_source_segments':3,'new_original_source_occurrences':3,'new_original_document_contexts':1,'whole_source_palette_DL_members_not_samples':5,'complete_source_inline_examples_not_samples':2,'existing_Color4_manifest_references_not_new_samples':6,'existing_palette_rationale_sample_references_not_new_samples':1,'source_property_fields_outside_training':8,'source_computed_value_continuation_lines_outside_training':1,'source_grammar_blocks_outside_training':1,'source_WPT_paths_not_tests_executed':55,'literal_original_markup_events':sum(len(u[3]) for u in units),'literal_type_syntax_tokens_in_original_body':sum(raw.count(v) for _,raw,_,_ in units for v in LITERALS),'primary_excluded_source_prefix_gap_and_suffix_records':len(gaps),'source_raw_included_segment_bytes':sum(len(u[1].encode()) for u in units),'source_envelope_bytes':p['source_envelope']['utf8_byte_end']-p['source_envelope']['utf8_byte_start'],'new_independent_DL_member_example_palette_RGB_font_or_reuse_samples':0}
    expected={**groups,'LICENSE-NOTICE.txt':notice}
    assert set(g)==set(expected) and all(code(g[k])==code(v) for k,v in expected.items()) and code(m['counts'])==code(counts)
    assert m['whole_Fonts_document_or_continuous_task_completed'] is False and m['raw_material_counters_advanced'] is False and m['source_instructions_executed'] is False and m['model_training']==m['human_visual_review']=='not_performed'
    for k in ('new_network_bytes','new_independent_source_candidates','new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes'):assert type(m[k])is int and m[k]==0
    assert sum(x.stat().st_size for x in output.iterdir())<=p['maximum_new_payload_bytes']
    return {'state':'independent_complete_Fonts_all_five_palette_values_fallback_foreground_inline_examples_recursive_matching_index_mix_background_note_odd_quotes_property_continuation_colour_reuse_corpus_NOTICE_verified','manifest':str(mf.relative_to(ROOT)) if mf.is_relative_to(ROOT) else str(mf),'manifest_sha256':sha(mf.read_bytes()),'counts_checked':counts,'all_prior_original_knowledge_files_verified':len(files),'all_prior_original_knowledge_records_verified':records,'prior_Fonts_source_occurrence_ranges_verified':len(covered),'whole_five_value_DL_all_normal_color_scheme_foreground_first_background_metadata_fallback_identifier_and_recursive_one_or_more_matching_index_mix_conditions_verified':True,'all_three_complete_segments_and_two_inline_examples_odd_quotes_implicit_endings_literal_types_boolean_attrs_verified':True,'eight_property_fields_full_computed_equivalence_continuation_grammar_WPT55paths_raw_once_in_primary_gaps_not_training_or_executed':True,'six_Color4_manifests_and_old_palette_rationale_referenced_not_copied_regenerated_or_recounted':True,'no_native_RGB_palette_preference_visual_current_browser_or_model_evidence_inferred':True,'source_network_calls':0,'producer_imported_or_executed_by_auditor':False,'whole_Fonts_document_and_continuous_task_remain_open':True,'validator_sha256':sha(Path(__file__).read_bytes()),'independent_helper_fingerprints':{'validate_w3c_css_fonts_color_intro.py':sha((ROOT/'scripts/validate_w3c_css_fonts_color_intro.py').read_bytes()),**av['independent_helper_fingerprints']}}


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',required=True,type=Path);ap.add_argument('--report',type=Path);a=ap.parse_args();v=validate(a.output)
    if a.report:
        assert not a.report.exists();a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'state':v['state'],'manifest_sha256':v['manifest_sha256'],'counts':v['counts_checked']}))
