"""Original spatial type source geometry, inside-thesis-caption provenance and distinct resource lead boundaries."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/using_type_in_ar_and_vr/'
NATIVE_IDS=['introducing_ar_vr','designing_for_ar_vr','type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr']
THESIS_SCOPE='complete_inside_figure_external_thesis_attribution_caption_provenance_only'
LEAD_SCOPE='original_standalone_useful_links_lead_source_metadata_only'
RESOURCE_ROLE='original_ar_vr_useful_links_provenance_only'
GUIDANCE_ROLES={'original_three_spatial_variable_axis_examples','original_three_3d_2d_legibility_tips'}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or native!=NATIVE_IDS or selected!=native[:2]:
        raise ValueError('Keep one exact absent five-link AR/VR module, two selected native-first body IDs and three unmaterialized targets')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|jpg|png)',relative):raise ValueError('Keep only exact inert original spatial SVG/JPG/PNG paths')
    return str(PurePosixPath(path).parent/relative)


def spatial_figure(text,figure):
    raw=figure.group();images=list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[A-Za-z0-9._-]+\.(?:svg|jpg|png))\)',raw));caps=list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',raw));start=figure.start()
    if len(images)!=1 or len(caps)!=1 or raw.count('![')!=1 or raw.count('<figcaption>')!=1:raise ValueError('One reviewed spatial figure requires one exact inert image and one literal inside caption')
    image=images[0];cap=caps[0]
    return {'source_figure_span':span(text,figure.start(),figure.end()),'source_reference_syntax_original':'html_figure',
        'image_path_original':image[2],'image_path_source_span':span(text,start+image.start(2),start+image.end(2)),
        'source_alt_text_original':image[1],'source_alt_span':span(text,start+image.start(1),start+image.end(1)),
        'source_caption_text_original':cap[1],'source_caption_span':span(text,start+cap.start(1),start+cap.end(1))}


def spatial_list(text,a,b,boundary,lead_holds):
    raw=text[a:b];role=boundary['kind'];lead=boundary['source_lead_original'];separate=boundary['source_separate_resource_lead_span'];lines=raw.splitlines(keepends=True);cursor=a;lead_span=None
    if boundary['source_span']!=span(text,a,b) or role not in GUIDANCE_ROLES|{RESOURCE_ROLE}:raise ValueError('Keep exact reviewed source guidance/resource intervals')
    if lead is not None:
        if role!=RESOURCE_ROLE or lead!='Useful links:' or separate is not None or lines[0].rstrip('\r\n')!=lead:raise ValueError('Only the original same-block resource lead belongs inside the list interval')
        lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:]
    if role==RESOURCE_ROLE:
        if len(lines)!=(10 if lead else 4):raise ValueError('Keep all original four/ten resource items')
        if lead is None:
            matches=[h for h in lead_holds if h['source_span']==separate]
            if len(matches)!=1 or separate['unicode_end']>=a or text[separate['unicode_end']:a]!='\n\n':raise ValueError('The separate original resource lead requires its own exact earlier metadata block and blank-line gap')
    elif len(lines)!=3 or lead is not None or separate is not None:raise ValueError('Each reviewed guidance list has three literal items and no in-block resource lead')
    if len(lines)!=boundary['source_item_count']:raise ValueError('Do not drop/merge original source list lines')
    items=[]
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Preserve original dash markers and complete source item text')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':'-','source_explicit_number_original':None,
            'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(value)),
            'source_item_text_span':span(text,cursor+2,cursor+len(value)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Preserve the full source list interval and original line endings')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':lead,'source_lead_span':lead_span,
        'source_separate_resource_lead_span':separate,'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_spatial_article(text,holds,boundaries,caption_boundaries):
    blocks=original_blocks(text);available=set(blocks);figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));images=[spatial_figure(text,f) for f in figures];held=set();lead_holds=[];caption_holds=[]
    for h in holds:
        sp=h['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if span(text,*key)!=sp:raise ValueError('Preserve each exact original source hold span')
        if h['scope']==LEAD_SCOPE:
            if key not in available or key in held or text[key[0]:key[1]]!=h['source_resource_lead_original'] or h['source_resource_lead_original']!='Useful links:' or h['attribution_original'] is not None:raise ValueError('Keep the standalone Useful links lead as metadata, not author prose or an invented in-block lead')
            held.add(key);lead_holds.append(h)
        elif h['scope']==THESIS_SCOPE:
            matches=[f for f in images if f['source_caption_span']==sp and 'Source: Chlumsky, V.' in f['source_caption_text_original']]
            if len(matches)!=1 or h['attribution_original'] not in matches[0]['source_caption_text_original']:raise ValueError('Only the complete inside-figure external thesis caption is reviewed as provenance')
            caption_holds.append(h)
        else:raise ValueError('Unreviewed spatial source gap')
    external=[f for f in images if 'Source: Chlumsky, V.' in f['source_caption_text_original']]
    if len(external)!=len(caption_holds) or len(external)!=len(caption_boundaries):raise ValueError('Every original external-thesis caption requires an explicit complete source-only hold/context')
    for image in external:
        matches=[b for b in caption_boundaries if b['source_figure_span']==image['source_figure_span'] and b['source_caption_span']==image['source_caption_span'] and b['source_caption_text_original']==image['source_caption_text_original'] and b['scope']==THESIS_SCOPE and b['native_research_stimulus_or_thesis_rights_inferred'] is False]
        if len(matches)!=1:raise ValueError('Preserve the original figure/inside-caption provenance boundary without native research rights')
    approved={}
    for b in boundaries:
        sp=b['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in available or key in approved or key in held or span(text,*key)!=sp:raise ValueError('One exact whole source list needs one distinct reviewed boundary')
        approved[key]=b
    prose=[];headings=[];lists=[];consumed=set()
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held:continue
        if any(a<f.end() and f.start()<b for f in figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remaining.strip():raise ValueError('Never silently discard original text adjoining a figure')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in approved:lists.append(spatial_list(text,a,b,approved[a,b],lead_holds));consumed.add((a,b))
        elif heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw=='Useful links:' or raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed source resource lead/markup/list/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(approved)!=consumed:raise ValueError('Consume every original source list once')
    return prose,headings,images,lists
