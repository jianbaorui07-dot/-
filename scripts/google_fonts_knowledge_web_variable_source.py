"""Exact original axis/CSS tables and feature-reference lines; all source code stays inert."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure

BASE='cc-by-sa/knowledge/modules/using_type/'
FENCE_SCOPE='complete_original_web_variable_font_html_css_or_unlabelled_fence_held_not_executed'
COMMENT_SCOPE='complete_original_web_variable_font_editorial_comment_block_held_not_executed'
QUOTE_SCOPE='complete_original_external_mozilla_quotation_block_provenance_only'
TABLE_ROLE='original_five_registered_axis_and_css_attribute_reference_table'
FEATURE_ROLE='original_open_type_feature_reference_lines_inside_inert_unlabelled_fence'
LIST_COUNTS={'original_variable_font_self_hosting_descriptor_conditions':3,'original_two_conditional_font_style_scenarios':2}


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.svg',relative):
        raise ValueError('Only exact article-qualified inert source SVG references are reviewed')
    return str(PurePosixPath(path).parent/relative)


def source_list(text,a,b,boundary):
    role=boundary['kind'];raw=text[a:b]
    if role not in LIST_COUNTS or span(text,a,b)!=boundary['source_span'] or boundary['source_item_count']!=LIST_COUNTS[role] or boundary['source_lead_original'] is not None:
        raise ValueError('Preserve one reviewed complete source conditional list without an invented lead')
    lines=raw.splitlines(keepends=True);cursor=a;items=[]
    if len(lines)!=LIST_COUNTS[role]:raise ValueError('Keep each original condition as one source line')
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Keep original flat dash markers without invented nesting')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_parent_item_ordinal_from_indentation':None,
            'source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+2,cursor+len(value)),
            'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Retain complete original list bytes')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':None,'source_lead_span':None,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def source_axis_table(text,boundary):
    s=boundary['source_span'];a,b=s['unicode_start'],s['unicode_end']
    if boundary['kind']!=TABLE_ROLE or span(text,a,b)!=s or boundary['source_data_row_count']!=5 or boundary['source_column_count']!=2 or boundary['source_header_cell_count']!=2 or boundary['source_separator_cells_are_syntax_only'] is not True:
        raise ValueError('Only the reviewed complete five-row/two-column source axis/CSS table is supported')
    rows=[];cursor=a
    for ordinal,line in enumerate(text[a:b].splitlines(keepends=True)):
        raw=line.rstrip('\r\n');pipes=[i for i,c in enumerate(raw) if c=='|']
        if len(pipes)!=3 or pipes[0]!=0 or pipes[-1]!=len(raw)-1:raise ValueError('Retain exactly two source cells with both outside pipes')
        cells=[]
        for col,(lo,hi) in enumerate(zip(pipes,pipes[1:])):
            lo+=1;lexeme=raw[lo:hi];left=lo;right=hi
            while left<right and raw[left]==' ':left+=1
            while right>left and raw[right-1]==' ':right-=1
            if left==right or '\t' in lexeme:raise ValueError('No source empty/tab-padded cell was reviewed')
            cells.append({'source_cell_column_ordinal':col,'source_cell_lexeme_between_pipes_original':lexeme,'source_cell_content_without_ascii_delimiter_padding':raw[left:right],
                'source_cell_span':span(text,cursor+lo,cursor+hi),'source_cell_content_span':span(text,cursor+left,cursor+right),'only_ascii_delimiter_padding_removed_for_content_field':True})
        values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal==0:
            if values!=['Axis & Abbreviation:','CSS attribute:']:raise ValueError('Keep the original axis/CSS source header labels')
            role='original_header_row'
        elif ordinal==1:
            if values!=['---','---']:raise ValueError('The exact separator cells remain syntax only')
            role='original_separator_syntax_only'
        else:role='original_axis_css_reference_data_row'
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':raw,
            'source_row_span':span(text,cursor,cursor+len(raw)),'source_row_has_trailing_pipe_original':True,'source_following_line_ending_original':line[len(raw):],
            'source_cells_original_in_order':cells});cursor+=len(line)
    if len(rows)!=7 or cursor!=b:raise ValueError('Keep the header, separator and all five original data rows')
    return {'source_table_role':TABLE_ROLE,'source_table_span':s,'source_rows_original_in_order':rows}


def source_feature_reference(text,boundary):
    s=boundary['source_span'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if boundary['kind']!=FEATURE_ROLE or span(text,a,b)!=s or boundary['source_feature_line_count']!=20 or boundary['source_fence_info_string_original']!='' or boundary['reference_lines_are_not_executable_css'] is not True:
        raise ValueError('Only twenty original literal feature lines inside the whole unlabelled inert fence are reviewed')
    lines=raw.splitlines(keepends=True)
    if len(lines)!=22 or lines[0]!='```\n' or lines[-1]!='```':raise ValueError('Keep the exact whole unlabelled source fence without dropping blank lines')
    rows=[];cursor=a+len(lines[0])
    for ordinal,line in enumerate(lines[1:-1]):
        value=line.rstrip('\r\n');m=re.fullmatch(r'([^\n()]+) \(([^\n()]+)\)',value)
        if m is None:raise ValueError('Keep literal feature name/code-expression source grammar without normalization')
        rows.append({'source_feature_line_ordinal':ordinal,'source_line_markup_original':value,'source_feature_name_original':m[1],'source_code_expression_original':m[2],
            'source_line_span':span(text,cursor,cursor+len(value)),'source_feature_name_span':span(text,cursor+m.start(1),cursor+m.end(1)),
            'source_code_expression_span':span(text,cursor+m.start(2),cursor+m.end(2)),'source_following_line_ending_original':line[len(value):],
            'source_range_expression_expanded_or_code_corrected':False});cursor+=len(line)
    if cursor+3!=b:raise ValueError('Retain every original feature reference source byte')
    return rows


def structured_variable_article(text,holds,boundaries,table_boundaries):
    blocks=original_blocks(text);available=set(blocks);fences={(m.start(),m.end()):m[1] for m in re.finditer(r'(?m)^```([^\r\n]*)\r?\n[\s\S]*?^```[ \t]*(?=\r?\n|$)',text)}
    held=set();held_fences=set();lists={};tables={};used_lists=set();used_tables=set()
    for h in holds:
        s=h['source_span'];key=s['unicode_start'],s['unicode_end'];raw=text[key[0]:key[1]]
        if key in held or span(text,*key)!=s:raise ValueError('Keep exact distinct original source exclusions')
        if h['scope']==FENCE_SCOPE:
            if key not in fences or fences[key] not in ('','html','css') or h['source_fence_info_string_original']!=fences[key]:raise ValueError('Every code/reference fence remains whole and inert with its original info string')
            held_fences.add(key)
        elif h['scope']==COMMENT_SCOPE:
            if key not in available or not raw.startswith('[//]:'):raise ValueError('Keep the whole source editorial comment')
        elif h['scope']==QUOTE_SCOPE:
            if key not in available or not raw.startswith('> The issue with using font-feature-settings for everything') or not raw.endswith('\n>'):raise ValueError('Keep the complete Mozilla-attributed quotation as an inert provenance gap')
        else:raise ValueError('Unreviewed quote/comment/code boundary')
        held.add(key)
    if held_fences!=set(fences):raise ValueError('Do not let unreviewed executable-looking source code become author knowledge')
    for collection,approved in [(lists,boundaries),(tables,table_boundaries)]:
        for row in approved:
            s=row['source_span'];key=s['unicode_start'],s['unicode_end']
            if key not in available or key in collection or key in held or span(text,*key)!=s:raise ValueError('Keep complete original distinct reviewed list/table blocks')
            collection[key]=row
    if lists.keys()&tables.keys():raise ValueError('A source block cannot be both a list and a table')
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));standalone=[]
    if any(a<f.end() and f.start()<b for a,b in held for f in figures):raise ValueError('Code/quote exclusions cannot consume a source figure')
    for a,b in blocks:
        if any(a<hi and lo<b for lo,hi in held) or any(a<f.end() and f.start()<b for f in figures):continue
        if text[a:b].startswith('!['):
            m=re.compile(r'!\[[^\]\r\n]*\]\(images/[A-Za-z0-9._-]+\.svg\)').fullmatch(text,a,b)
            if m is None:raise ValueError('Keep one complete inert original standalone SVG image block')
            standalone.append(m)
    image_intervals={(m.start(),m.end()) for m in standalone};prose=[];headings=[];literal_lists=[];literal_tables=[]
    for a,b in blocks:
        if any(a<hi and lo<b for lo,hi in held) or any(a<f.end() and f.start()<b for f in figures) or (a,b) in image_intervals:continue
        raw=text[a:b];h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in lists:literal_lists.append(source_list(text,a,b,lists[a,b]));used_lists.add((a,b))
        elif (a,b) in tables:literal_tables.append(source_axis_table(text,tables[a,b]));used_tables.add((a,b))
        elif h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed list/table/code/comment/quote/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(lists)!=used_lists or set(tables)!=used_tables:raise ValueError('Consume every reviewed source list and table once')
    images=[original_figure(text,m) for m in figures]+[{**original_figure(text,m),'source_reference_syntax_original':'standalone_markdown_image'} for m in standalone]
    images.sort(key=lambda r:r['source_figure_span']['unicode_start'])
    return prose,headings,images,literal_lists,literal_tables
