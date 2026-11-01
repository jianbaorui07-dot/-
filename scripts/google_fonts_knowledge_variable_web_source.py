"""Original variable-web loose paragraph lists, three-line palette scenarios and literal empty-header benchmark tables."""
import re

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/using_variable_fonts_on_the_web/'
NATIVE_IDS=['variable_fonts_are_here','web_font_comparisons_variable_vs_static','optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts']
LOOSE_COUNTS={'original_variable_web_loose_compress_guidance_list':4,'original_variable_web_loose_finesse_guidance_list':3,'original_variable_web_loose_express_guidance_list':5}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or native!=NATIVE_IDS or selected!=native[:2]:raise ValueError('Keep the absent exact five-field variable-web module, two native-first selected IDs and three unmaterialized targets')
    return selected_new_lessons(native,old_ids,selected,available)


def original_loose_list(text,boundary,available):
    sp=boundary['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];items=boundary['source_item_block_spans_in_original_order'];gaps=boundary['source_blank_line_gaps_in_original_order'];role=boundary['kind']
    if role not in LOOSE_COUNTS or len(items)!=LOOSE_COUNTS[role] or boundary['source_item_count']!=len(items) or len(gaps)!=len(items)-1 or span(text,a,b)!=sp or text[a:b]!=boundary['source_list_markup_original']:raise ValueError('Keep the complete reviewed four/three/five-item original loose list and its exact whole markup')
    hs=boundary['source_section_heading_span'];section=boundary['source_section_heading_title_original']
    if section not in ('Compress','Finesse','Express') or text[hs['unicode_start']:hs['unicode_end']]!='## '+section or role!='original_variable_web_loose_'+section.lower()+'_guidance_list':raise ValueError('Bind the exact original section heading without retitling the source list')
    out=[];seen=set()
    for ordinal,item_sp in enumerate(items):
        ia,ib=item_sp['unicode_start'],item_sp['unicode_end'];raw=text[ia:ib]
        if (ia,ib) not in available or (ia,ib) in seen or span(text,ia,ib)!=item_sp or not raw.startswith('- ') or not raw[2:].strip() or '\n' in raw:raise ValueError('Each original loose dash item occupies one complete source paragraph block')
        seen.add((ia,ib));gap_span=None;gap=''
        if ordinal<len(gaps):
            next_start=items[ordinal+1]['unicode_start'];g=gaps[ordinal];gap_span=span(text,ib,next_start);gap=text[ib:next_start]
            if g['source_span']!=gap_span or g['source_lexeme_original']!=gap or gap!='\n\n':raise ValueError('Do not flatten or invent the original double-newline loose-list item gaps')
        out.append({'source_item_ordinal':ordinal,'source_item_markup_original':raw,'source_item_text_original':raw[2:],
            'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_indentation_spaces_original':0,
            'source_item_span':item_sp,'source_item_text_span':span(text,ia+2,ib),
            'source_following_blank_line_gap_span':gap_span,'source_following_blank_line_gap_original':gap})
    if items[0]['unicode_start']!=a or items[-1]['unicode_end']!=b:raise ValueError('The whole loose-list interval includes exactly its original first through last items and internal gaps')
    return {'source_list_role':role,'source_span':sp,'source_list_markup_original':text[a:b],'source_section_heading_span':hs,
        'source_section_heading_title_original':section,'source_items_original_in_order':out,
        'source_blank_line_gaps_in_original_order':gaps,'source_loose_list_blank_lines_preserved':True}


def original_palette_context(text,boundary,available,table_spans):
    sp=boundary['source_block_span'];a,b=sp['unicode_start'],sp['unicode_end'];raw=text[a:b];lines=raw.splitlines(keepends=True)
    if boundary['kind']!='original_three_line_variable_static_test_palette_context' or (a,b) not in available or span(text,a,b)!=sp or len(lines)!=3:raise ValueError('Keep the complete original heading/variant/configuration three-line palette source block')
    first=lines[0].rstrip('\r\n');variant=lines[1].rstrip('\r\n');descriptor=lines[2].rstrip('\r\n');number=boundary['source_palette_ordinal_lexeme_original'];hs=boundary['source_heading_span'];vs=boundary['source_variant_labels_line_span'];ds=boundary['source_declared_variants_axes_sources_line_span'];va=a+len(lines[0]);da=va+len(lines[1])
    if number not in list('12345') or first!='## Type Palette #'+number or boundary['source_heading_level']!=2 or boundary['source_heading_title_markup_original']!=first[3:] or hs!=span(text,a,a+len(first)) or vs!=span(text,va,va+len(variant)) or ds!=span(text,da,da+len(descriptor)) or variant!=boundary['source_variant_labels_line_original'] or descriptor!=boundary['source_declared_variants_axes_sources_line_original']:raise ValueError('Preserve all three palette source lines and exact scenario IDs/spans without converting them to preference ranks')
    ts=boundary['source_following_table_span'];start=ts['unicode_start'];gap=span(text,b,start)
    if ts not in table_spans or gap!=boundary['source_palette_to_table_gap_span'] or text[b:start]!=boundary['source_palette_to_table_gap_original'] or text[b:start]!='\n\n' or boundary['source_scenario_is_original_test_palette_not_preference_rank'] is not True:raise ValueError('Bind only the original following benchmark table and actual double-newline gap')
    return dict(boundary)


def original_benchmark_table(text,boundary):
    sp=boundary['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];raw_table=text[a:b]
    if boundary['kind']!='original_variable_static_benchmark_palette_five_row_five_column_source_table' or span(text,a,b)!=sp or raw_table!=boundary['source_table_markup_original'] or (boundary['source_columns'],boundary['source_data_rows'],boundary['source_header_and_data_cells'])!=(5,5,30):raise ValueError('Only the exact original five-row/five-column reported benchmark table is reviewed')
    rows=[];cursor=a
    for ordinal,line in enumerate(raw_table.splitlines(keepends=True)):
        raw=line.rstrip('\r\n')
        if not raw.startswith('|') or not raw.endswith('|'):raise ValueError('Preserve original benchmark table delimiters')
        pipes=[i for i,c in enumerate(raw) if c=='|'];intervals=[(lo+1,hi) for lo,hi in zip(pipes,pipes[1:])]
        if len(intervals)!=5:raise ValueError('Each source benchmark row has five original cells')
        cells=[]
        for column,(lo,hi) in enumerate(intervals):
            lexeme=raw[lo:hi];ca,cb=lo,hi
            while ca<cb and raw[ca]==' ':ca+=1
            while cb>ca and raw[cb-1]==' ':cb-=1
            empty=ca==cb
            if '\t' in lexeme or (empty and (ordinal,column)!=(0,0)):raise ValueError('Only the original first header cell is literally empty; never impute or rename it')
            cells.append({'source_cell_column_ordinal':column,'source_cell_lexeme_between_pipes_original':lexeme,
                'source_cell_content_without_ascii_delimiter_padding':raw[ca:cb],'source_cell_span':span(text,cursor+lo,cursor+hi),
                'source_cell_content_span':span(text,cursor+ca,cursor+cb),'source_cell_is_literal_empty_header':empty,
                'only_ascii_delimiter_padding_removed_for_content_field':True})
        values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal==0:
            if values!=boundary['source_header_content_original'] or values!=['','w/ static fonts','w/ variable fonts','total savings','% savings']:raise ValueError('Preserve original header labels including the empty string')
            role='original_header_row'
        elif ordinal==1:
            if values!=boundary['source_separator_markers_original'] or values!=[':--']*5:raise ValueError('Preserve original left-alignment separator markers as syntax only')
            role='original_separator_alignment_syntax_only'
        else:role='original_reported_benchmark_data_row'
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':raw,
            'source_row_span':span(text,cursor,cursor+len(raw)),'source_row_has_trailing_pipe_original':True,
            'source_following_line_ending_original':line[len(raw):],'source_cells_original_in_order':cells});cursor+=len(line)
    if cursor!=b or len(rows)!=7 or [r['source_cells_original_in_order'][0]['source_cell_content_without_ascii_delimiter_padding'] for r in rows[2:]]!=['# of font files','Total file size','Transfer time','Additional latency','Total load time']:raise ValueError('Keep all original reported metric rows, source units and table scope without recomputation')
    return {'source_table_role':boundary['kind'],'source_table_span':sp,'source_rows_original_in_order':rows}


def structured_variable_web_article(text,loose_boundaries,palette_boundaries,table_boundaries):
    blocks=original_blocks(text);available=set(blocks);item_blocks=set();palettes={};tables={};lists=[]
    for boundary in loose_boundaries:
        row=original_loose_list(text,boundary,available);keys={(sp['unicode_start'],sp['unicode_end']) for sp in boundary['source_item_block_spans_in_original_order']}
        if keys&item_blocks:raise ValueError('Every original loose item belongs to exactly one reviewed source list')
        item_blocks|=keys;lists.append(row)
    table_spans=[b['source_span'] for b in table_boundaries]
    for boundary in palette_boundaries:
        row=original_palette_context(text,boundary,available,table_spans);sp=row['source_block_span'];key=sp['unicode_start'],sp['unicode_end']
        if key in palettes or key in item_blocks:raise ValueError('One original three-line palette block requires one metadata context')
        palettes[key]=row
    for boundary in table_boundaries:
        sp=boundary['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in available or key in tables or key in palettes or key in item_blocks:raise ValueError('Keep each exact whole reported benchmark table once')
        tables[key]=original_benchmark_table(text,boundary)
    prose=[];headings=[];consumed_palettes=set();consumed_tables=set();consumed_items=set()
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in item_blocks:consumed_items.add((a,b));continue
        if (a,b) in palettes:
            p=palettes[a,b];headings.append({'level':2,'title_markup_original':p['source_heading_title_markup_original'],'source_span':p['source_heading_span']});consumed_palettes.add((a,b));continue
        if (a,b) in tables:consumed_tables.add((a,b));continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed list/palette/table/markup/media cannot become complete original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if consumed_items!=item_blocks or consumed_palettes!=set(palettes) or consumed_tables!=set(tables):raise ValueError('Consume every exact original source item, palette and table once')
    return prose,headings,lists,list(palettes.values()),list(tables.values())
