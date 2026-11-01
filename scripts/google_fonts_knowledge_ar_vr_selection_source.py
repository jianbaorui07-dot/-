"""Original remaining AR/VR guide blocks, six-column classification syntax and source caption absence."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/using_type_in_ar_and_vr/'
NATIVE_IDS=['introducing_ar_vr','designing_for_ar_vr','type_selection_for_ar_vr','spatial_classification_of_typography_in_ar_vr','technical_challenges_for_typography_in_ar_vr']
RESOURCE_ROLE='original_remaining_ar_vr_useful_links_provenance_only'
GUIDANCE_COUNTS={'original_counter_aperture_guidance':3,'original_font_weight_guidance':7,'original_width_distance_guidance':4,
    'original_x_height_guidance':4,'original_stroke_joint_observation_guidance':4,'original_stroke_ending_guidance':3}


def select_remaining_module(fields,old_ids,selected,available):
    native=[f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons']
    if native!=NATIVE_IDS or selected!=native[2:] or not set(native[:2])<=set(old_ids):raise ValueError('Keep the exact old five-field module and only its three unmaterialized native remaining body IDs')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|jpg|png)',relative):raise ValueError('Keep only exact inert original SVG/JPG/PNG source paths')
    return str(PurePosixPath(path).parent/relative)


def original_spatial_figure(text,figure):
    raw=figure.group();images=list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[A-Za-z0-9._-]+\.(?:svg|jpg|png))\)',raw));caps=list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',raw));start=figure.start()
    if len(images)!=1 or raw.count('![')!=1 or len(caps)>1 or raw.count('<figcaption>')!=len(caps):raise ValueError('Keep one exact source image and original zero/one inside-caption cardinality')
    image=images[0];row={'source_figure_span':span(text,figure.start(),figure.end()),'source_reference_syntax_original':'html_figure',
        'image_path_original':image[2],'image_path_source_span':span(text,start+image.start(2),start+image.end(2)),
        'source_alt_text_original':image[1],'source_alt_span':span(text,start+image.start(1),start+image.end(1)),
        'source_caption_text_original':None,'source_caption_span':None}
    if caps:
        cap=caps[0];row['source_caption_text_original']=cap[1];row['source_caption_span']=span(text,start+cap.start(1),start+cap.end(1))
    return row


def original_remaining_list(text,a,b,boundary):
    role=boundary['kind'];lead=boundary['source_lead_original'];raw=text[a:b];lines=raw.splitlines(keepends=True);cursor=a;lead_span=None
    if boundary['source_span']!=span(text,a,b):raise ValueError('Keep the complete original remaining source list interval')
    if role==RESOURCE_ROLE:
        if lead!='Useful links:' or lines[0].rstrip('\r\n')!=lead or boundary['source_item_count'] not in (2,3):raise ValueError('Retain the original in-block resource lead and all two/three inert links')
        lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:]
    elif role not in GUIDANCE_COUNTS or lead is not None or boundary['source_item_count']!=GUIDANCE_COUNTS[role]:raise ValueError('Only the six exact original cardinality-qualified guidance lists are reviewed')
    if len(lines)!=boundary['source_item_count']:raise ValueError('Do not truncate/merge/reorder original source list items')
    items=[]
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Preserve every complete original dash item and its marker')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':'-','source_explicit_number_original':None,
            'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(value)),
            'source_item_text_span':span(text,cursor+2,cursor+len(value)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Preserve source list byte interval and line endings')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':lead,'source_lead_span':lead_span,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def original_spatial_classification_table(text,boundary):
    sp=boundary['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];raw_table=text[a:b]
    if boundary['kind']!='original_six_category_six_column_spatial_typography_classification' or boundary['source_span']!=span(text,a,b) or boundary['source_table_markup_original']!=raw_table or (boundary['source_columns'],boundary['source_data_rows'],boundary['source_header_and_data_cells'])!=(6,6,42):raise ValueError('One exact original six-row/six-column spatial classification table is reviewed')
    rows=[];cursor=a;categories=[]
    for ordinal,line in enumerate(raw_table.splitlines(keepends=True)):
        raw=line.rstrip('\r\n')
        if not raw.startswith('|') or not raw.endswith('|'):raise ValueError('Preserve original leading and trailing spatial-table pipes')
        pipes=[i for i,c in enumerate(raw) if c=='|'];intervals=[(lo+1,hi) for lo,hi in zip(pipes,pipes[1:])]
        if len(intervals)!=6:raise ValueError('Every source spatial row has exactly six original cells')
        cells=[]
        for column,(lo,hi) in enumerate(intervals):
            lexeme=raw[lo:hi];ca,cb=lo,hi
            while ca<cb and raw[ca]==' ':ca+=1
            while cb>ca and raw[cb-1]==' ':cb-=1
            if ca==cb or '\t' in lexeme:raise ValueError('No empty/unknown-padding original spatial cell was reviewed')
            cells.append({'source_cell_column_ordinal':column,'source_cell_lexeme_between_pipes_original':lexeme,
                'source_cell_content_without_ascii_delimiter_padding':raw[ca:cb],'source_cell_span':span(text,cursor+lo,cursor+hi),
                'source_cell_content_span':span(text,cursor+ca,cursor+cb),'only_ascii_delimiter_padding_removed_for_content_field':True})
        values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal==0:
            if values!=boundary['source_table_header_cells_original']:raise ValueError('Keep original spatial header labels/punctuation')
            role='original_header_row'
        elif ordinal==1:
            if values!=['---']*6:raise ValueError('Keep the source separator as syntax, not six additional examples')
            role='original_separator_syntax_only'
        else:role='original_spatial_classification_data_row';categories.append(values[0])
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':raw,
            'source_row_span':span(text,cursor,cursor+len(raw)),'source_row_has_trailing_pipe_original':True,
            'source_following_line_ending_original':line[len(raw):],'source_cells_original_in_order':cells});cursor+=len(line)
    if cursor!=b or len(rows)!=8 or categories!=boundary['source_data_first_column_values_original'] or len(set(categories))!=6:raise ValueError('Keep all six unique literal source categories and original header/separator/data rows')
    return {'source_table_role':boundary['kind'],'source_table_span':sp,'source_rows_original_in_order':rows}


def structured_remaining_spatial_article(text,holds,boundaries,table_boundaries):
    if holds:raise ValueError('No held quote/code/comment/resource-lead gap is reviewed in the three remaining source guides')
    blocks=original_blocks(text);available=set(blocks);lists={};tables={};consumed_lists=set();consumed_tables=set();figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text))
    for boundary,dest in [(r,lists) for r in boundaries]+[(r,tables) for r in table_boundaries]:
        sp=boundary['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in available or key in lists or key in tables or span(text,*key)!=sp:raise ValueError('Keep each whole exact original list/table block once')
        dest[key]=boundary
    prose=[];headings=[];original_lists=[];original_tables=[]
    for a,b in blocks:
        raw=text[a:b]
        if any(a<f.end() and f.start()<b for f in figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remaining.strip():raise ValueError('Never drop original source prose adjoining a figure')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in lists:original_lists.append(original_remaining_list(text,a,b,lists[a,b]));consumed_lists.add((a,b))
        elif (a,b) in tables:original_tables.append(original_spatial_classification_table(text,tables[a,b]));consumed_tables.add((a,b))
        elif heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed source list/table/markup/media cannot become complete author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(lists)!=consumed_lists or set(tables)!=consumed_tables:raise ValueError('Consume every exact source list/table once')
    return prose,headings,[original_spatial_figure(text,f) for f in figures],original_lists,original_tables
