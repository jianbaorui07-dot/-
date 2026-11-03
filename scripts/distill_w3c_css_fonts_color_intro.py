#!/usr/bin/env python3
"""Complete color-font rationale and three literal designer captions with native-rights boundaries."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import tempfile

import distill_w3c_css_fonts_variation_settings as prior
import distill_w3c_css_text_increment as corpus_reader
import distill_w3c_css_text_source_association as headings
import distill_w3c_css_grid_original as original

ROOT=Path(__file__).resolve().parents[1]
PLAN='intake/discovery/20261102-w3c-css-fonts4-color-font-intro-context-001-plan.json'
PLAN_SHA='32fb353b981845f481833ace20e736140ef774d415fa0ab3346813c8d509a8e1'
OUTPUT='catalog/distilled/w3c-css-fonts4/color-font-intro-context-001'
REPEAT='unchanged_after_complete_color_font_eight_segment_rationale_three_exact_designer_captions_figure_WPT_comment_provenance_colour_corpus_rights_NOTICE_plan_scripts_and_output_SHA_verification'
SCRIPTS=['distill_w3c_css_fonts_color_intro.py',*prior.SCRIPTS]
ROLES=['mandatory_whole_color_font_intrinsic_glyph_edges_and_colors_intro', 'mandatory_complete_Multicolore_caption_original_name_and_designer', 'mandatory_complete_Magical_Unicorn_caption_original_name_and_designer', 'mandatory_complete_Reem_Kufi_caption_original_names_and_designers_trailing_space', 'mandatory_whole_emoji_fixed_colors_versus_stylesheet_control_rationale', 'mandatory_whole_two_ways_font_palette_selection_and_font_palette_values_override_or_new_palette', 'mandatory_whole_indexed_geometry_lookup_multiple_palettes_font_designer_pleasing_results_rationale', 'mandatory_whole_some_formats_uncolored_outline_alongside_colored_versions']
SCOPE_KEYS=('mandatory_original_segments', 'source_envelope', 'source_complete_figures', 'source_WPT_metadata', 'source_inactive_comment_provenance', 'existing_color_original_manifest_references', 'source_name_and_rights_scope')
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def code(v):return original.code(v)
def digest(v):return sha(code(v).encode())[:24]





class InertColorCaptionMarkup(HTMLParser):
    def __init__(self,raw,start):
        super().__init__(convert_charrefs=True);self.raw=raw;self.start=start;self.lines=[0]+[m.end() for m in re.finditer('\n',raw)];self.parts=[];self.events=[]
    def pos(self):
        line,col=self.getpos();return self.lines[line-1]+col
    def handle_starttag(self,tag,attrs):
        if tag!='figcaption' or attrs:raise ValueError('Only exact inert original caption tags without attributes allowed')
        a=self.pos();b=a+len(self.get_starttag_text());self.events.append({'event_kind':'start_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_endtag(self,tag):
        if tag!='figcaption':raise ValueError('Only original caption end tags allowed')
        a=self.pos();b=self.raw.index('>',a)+1;self.events.append({'event_kind':'end_tag','tag_original':tag,'source_token_original':self.raw[a:b],'source_unicode_start':self.start+a,'source_unicode_end':self.start+b,'source_attributes_as_inert_data':[]})
    def handle_data(self,data):self.parts.append(data)
    def handle_comment(self,data):raise ValueError('Inactive comments outside original training prose')
    def handle_decl(self,data):raise ValueError('Declarations excluded')
    def handle_pi(self,data):raise ValueError('Processing instructions excluded')

def parse_rich(raw,start):
    parser=InertColorCaptionMarkup(raw,start);parser.feed(raw);parser.close();return ' '.join(''.join(parser.parts).split()),parser.events

def inputs(plan_path):
    if sha(plan_path.read_bytes())!=PLAN_SHA:raise ValueError('Exact complete color-font intro context plan required')
    p=read(plan_path);base=p['frozen_variation_settings_plan'];scope=p['source_scope_qualification'];anchor=p['execution_anchor_manifest']
    for e in (base,scope,anchor):
        if sha((ROOT/e['path']).read_bytes())!=e['sha256']:raise ValueError('Frozen original source scope/anchor differs')
    _,bp,notices,mfs,files,records,text,_=prior.inputs(ROOT/base['path']);am,ag=original.preceding.context.earlier.original.frozen(ROOT/anchor['path'])
    if am['plan']!=base['path'] or am['input_fingerprint']['plan_sha256']!=base['sha256']:raise ValueError('Accepted complete variation context anchor required')
    for name,h in am['input_fingerprint']['scripts'].items():
        if sha((ROOT/'scripts'/name).read_bytes())!=h:raise ValueError('Accepted source adapter differs')
    e=next(e for e in am['outputs'] if e['path']=='original-knowledge.jsonl');files[str(Path(anchor['path']).parent/e['path'])]={'bytes':e['bytes'],'sha256':e['sha256'],'source_manifest':anchor['path'],'source_manifest_sha256':anchor['sha256']};mfs[anchor['path']]=anchor['sha256'];known,records=corpus_reader.verify_complete_corpus(files)
    if (len(files),records)!=(142,2195) or any(p[k]!=bp[k] for k in ('repo','revision','document_path','source_document','data_license')):raise ValueError('All142 original files2195 records/actual fixed Fonts source required')
    if type(p['color_font_intro_context_version'])is not int or p['color_font_intro_context_version']!=1 or (p['maximum_new_download_bytes'],p['maximum_new_payload_bytes'],p['minimum_free_bytes'],p['pending_archive_limit_bytes'])!=(0,65536,6442450944,8589934592):raise ValueError('Typed bounded color-font version/cloud limits required')
    q=read(ROOT/scope['path'])
    if any(q[k]!=p[k] for k in SCOPE_KEYS) or q['whole_Fonts_document_or_continuous_task_completed'] is not False:raise ValueError('Complete qualified color-font scope/open task required')
    covered=[]
    for name in mfs:
        old,g=original.preceding.context.earlier.original.frozen(ROOT/name)
        if (old.get('source_repo'),old.get('source_revision'),old.get('document_path'))==(p['repo'],p['revision'],p['document_path']):
            for row in g['source-occurrences.jsonl']:
                s=row['source_selector_original'];covered.append((s['unicode_start'],s['unicode_end']))
    if len(covered)!=122:raise ValueError('All122 prior Fonts ranges required')
    def span(s,key):
        a,b=s['unicode_start'],s['unicode_end']
        if type(a)is not int or type(b)is not int or not a<b or sha(text[a:b].encode())!=s[key] or (len(text[:a].encode()),len(text[:b].encode()),text.count('\n',0,a)+1,text.count('\n',0,b)+1)!=(s['utf8_byte_start'],s['utf8_byte_end'],s['source_start_line'],s['source_end_line']):raise ValueError('Exact original global offsets/hash/UTF8/lines required')
        return text[a:b]
    ss=p['mandatory_original_segments'];units=[];seen=set();last=-1
    if len(ss)!=8 or [s['role_in_association'] for s in ss]!=ROLES:raise ValueError('All eight complete color-font rationale/caption segments required')
    for s in ss:
        a,b=s['unicode_start'],s['unicode_end'];raw=span(s,'source_raw_segment_sha256')
        if not last<a or any(x<b and a<y for x,y in covered) or re.search(r'<!--|<(?:script|style|pre|wpt|object|img)\b',raw,re.I) or headings.literal_heading_chain(text,a)!=s['section_heading_chain_original'] or s['section_informative_marker_original'] is not None:raise ValueError('Whole unique color-font spans/exact heading contexts required')
        last=b;plain,events=parse_rich(raw,a);rh,dh=sha(raw.encode()),sha(plain.encode())
        if rh in known or dh in known or rh in seen or dh in seen:raise ValueError('Prior raw/plain source text requires explicit reuse')
        seen.update((rh,dh));units.append((s,raw,plain,events))








    required=[['not just the contours describing the edges of glyphs,','but also the colors present inside the glyphs.'],['Multicolore, by Ivan Filipov'],['Magical Unicorn Neue Pro, by Arthur Reinders Folmer'],['Reem Kufi Ink, by Khaled Hosny and Santiago Orozco'],['For some uses, such as emoji,','having the colors fixed in the font is appropriate.','For others, there is a need to control the colors used from a stylesheet.'],["The 'font-palette' property allows selecting one of several different palettes contained in the font.","The ''@font-palette-values'' rule allows overriding one or more colors from within a palette or even the creation of an entirely different palette."],['colors are referenced by index when describing the geometry of each glyph.','resolved within a current active palette using a lookup table present inside the font.','many fonts contain multiple palettes,','complementary colors chosen by the font designer to provide pleasing visual results.'],['some color font file formats','provide a regular, uncolored glyph outline as well as the colored versions.']]
    if any(any(s not in u[2] for s in expected) for u,expected in zip(units,required)):raise ValueError('All eight full original contour/caption/emoji/two-controls/indexed-designer-palette/some-outline contexts required')
    env=span(p['source_envelope'],'source_raw_envelope_sha256')
    if len(env.encode())!=2727 or sum(len(u[1].encode()) for u in units)!=1365 or (p['source_envelope']['unicode_start'],p['source_envelope']['unicode_end'])!=(ss[0]['unicode_start'],ss[-1]['unicode_end']):raise ValueError('Exact1365-byte selected prose/2727-byte whole source envelope required')
    figures=p['source_complete_figures']
    if len(figures)!=3 or [v['source_figure_id_original'] for v in figures]!=['multicolore','magicalunicorn','reemkufi'] or [v['mandatory_caption_source_segment_ordinal'] for v in figures]!=[2,3,4]:raise ValueError('All three original complete figures/captions required')
    for v in figures:
        raw=span(v,'source_raw_figure_sha256');img=re.search(r'<img ([^>]+)>',raw);attrs=[list(a) for a in re.findall(r'([a-z]+)="([^"]*)"',img.group(1))];caption=re.search(r'<figcaption>([^<]*)</figcaption>',raw);s=ss[v['mandatory_caption_source_segment_ordinal']-1]
        if not raw.startswith('\t<figure id="'+v['source_figure_id_original']+'">') or not raw.endswith('</figure>') or attrs!=v['source_image_attributes_in_original_order'] or [k for k,_ in attrs]!=['src','width','height','alt'] or caption.group(1)!=v['source_caption_inner_text_original'] or not v['unicode_start']<=s['unicode_start']<s['unicode_end']<=v['unicode_end'] or v['source_caption_and_wrapper_exact_not_visual_review'] is not True:raise ValueError('Exact source image attributes/whole figure/caption membership required without native rights inference')
    if figures[2]['source_caption_inner_text_original']!='Reem Kufi Ink, by Khaled Hosny and Santiago Orozco ' or [v['source_image_attributes_in_original_order'][0][1] for v in figures]!=['images/multicolore.png','images/please.png','./images/Reem-Kufi.png']:raise ValueError('Original caption trailing space/path spelling must remain')
    w=p['source_WPT_metadata'];rw=span(w,'source_raw_WPT_sha256')
    if [s.strip() for s in rw.splitlines()[1:-1]]!=w['source_WPT_paths_in_original_order'] or w['source_WPT_paths_in_original_order']!=['font-colorization.html'] or any(s['unicode_start']<w['unicode_end'] and w['unicode_start']<s['unicode_end'] for s in ss):raise ValueError('Single original WPT path outside training, not executed required')
    comments=p['source_inactive_comment_provenance']
    if len(comments)!=2:raise ValueError('Both inactive comments outside training required')
    for v in comments:
        raw=span(v,'source_raw_inactive_comment_sha256')
        if not raw.startswith('<!--') or not raw.endswith('-->') or v['active_training_prose'] is not False or any(s['unicode_start']<v['unicode_end'] and v['unicode_start']<s['unicode_end'] for s in ss):raise ValueError('Exact inactive comment bytes must remain outside training without execution')
    refs=p['existing_color_original_manifest_references']
    if len(refs)!=6 or {v['manifest'] for v in refs}!={name for name in mfs if name.startswith('catalog/distilled/w3c-css-color4/')}:raise ValueError('All six existing Color4 manifests must be referenced only')
    for v in refs:
        om,og=original.preceding.context.earlier.original.frozen(ROOT/v['manifest'])
        if sha((ROOT/v['manifest']).read_bytes())!=v['manifest_sha256'] or v['manifest_sha256']!=mfs[v['manifest']] or v['existing_original_knowledge_records']!=len(og['original-knowledge.jsonl']) or type(v['existing_original_knowledge_records'])is not int or v['reference_not_new_sample_colour_palette_font_or_native_asset'] is not True:raise ValueError('Existing Color4 whole-output evidence must stay immutable without new sample counts')
    rights=p['source_name_and_rights_scope']
    if type(rights['new_native_fonts_images_RGB_values_colour_palettes_canonical_designers_or_human_votes'])is not int or rights['new_native_fonts_images_RGB_values_colour_palettes_canonical_designers_or_human_votes']!=0 or any(rights[k] is not True for k in ('source_font_and_designer_strings_are_literal_caption_attributions_not_canonical_identity_links','native_font_and_image_permissions_or_bytes_not_verified','source_designer_pleasing_visual_results_statement_not_new_preference_vote_or_visual_proof','source_captions_trailing_space_names_and_distinct_relative_image_paths_not_normalized')):raise ValueError('Literal source names/no native rights/identity/visual/RGB/palette/vote inference required')
    return p,bp,notices,mfs,files,records,text,units

def build(plan_path,output):
    plan_path,output=plan_path.resolve(),output.resolve();p,bp,notices,mfs,files,records,text,units=inputs(plan_path)
    if output!=ROOT/OUTPUT:raise ValueError('Exact complete color-font intro output required')
    fp={'plan_sha256':sha(plan_path.read_bytes()),'qualified_source_scope_sha256':p['source_scope_qualification']['sha256'],'frozen_variation_settings_plan_sha256':p['frozen_variation_settings_plan']['sha256'],'execution_anchor_manifest_sha256':p['execution_anchor_manifest']['sha256'],'accepted_original_manifests':mfs,'scripts':{name:sha((ROOT/'scripts'/name).read_bytes()) for name in SCRIPTS}}
    if output.exists():
        m,_=original.preceding.context.earlier.original.frozen(output/'manifest.json')
        if m['input_fingerprint']!=fp:raise ValueError('Changed source/plan/scripts require new version')
        print(json.dumps({'state':REPEAT,'counts':m['counts']}));return
    h=read(ROOT/'catalog/handoff-20261026.json');nxt=read(ROOT/h['latest_iteration'])['next_work']
    if h['latest_iteration']!=p['preceding_iteration'] or nxt['plan']!=PLAN or nxt['plan_sha256']!=PLAN_SHA:raise ValueError('Latest exact accepted color-font intro handoff required')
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
    data={name:''.join(code(row)+'\n' for row in values).encode() for name,values in groups.items()};data['LICENSE-NOTICE.txt']=notice.encode();m={'state':'complete_original_Fonts_color_support_three_captions_and_palette_rationale_prepared','color_font_intro_context_version':1,'source_repo':p['repo'],'source_revision':p['revision'],'document_path':p['document_path'],'data_license':p['data_license'],'plan':PLAN,'input_fingerprint':fp,'counts':counts,'training_prose_payload_files':['original-knowledge.jsonl'],'frozen_prior_original_knowledge_files_checked':len(files),'frozen_prior_original_knowledge_records_checked':records,'whole_Fonts_document_or_continuous_task_completed':False,'new_network_bytes':0,'new_independent_source_candidates':0,'new_document_source_candidates':0,'new_independent_designs':0,'new_original_images_archived':0,'new_human_preference_votes':0,'raw_material_counters_advanced':False,'source_instructions_executed':False,'model_training':'not_performed','human_visual_review':'not_performed','outputs':[{'path':name,'bytes':len(b),'sha256':sha(b)} for name,b in data.items()]};data['manifest.json']=(code(m)+'\n').encode();size=sum(map(len,data.values()))
    if size>p['maximum_new_payload_bytes'] or shutil.disk_usage(ROOT).free<p['minimum_free_bytes']+size:raise ValueError('Bounded output or cloud reserve reached: '+str(size))
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.'+output.name+'-',dir=output.parent) as folder:
        ready=Path(folder)/'verified';ready.mkdir()
        for name,b in data.items():(ready/name).write_bytes(b)
        ready.rename(output)
    print(json.dumps({'state':m['state'],'counts':counts,'derived_payload_bytes':size}))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--plan',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);ap.add_argument('--offline',action='store_true',required=True);a=ap.parse_args()
    with (ROOT/'.collection-work/metadata-cache/rapidata-parquet-reconcile/intake.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);build(a.plan,a.output)
