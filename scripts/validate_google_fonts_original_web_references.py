"""Independent original two-column table and unlabelled feature-reference reconstruction."""
import collections
import re

from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest,span


def audit_axis_table(text,boundary,provenance,article_ref,mf):
    s=boundary['source_span'];a,b=s['unicode_start'],s['unicode_end'];assert span(text,a,b)==s
    assert boundary['kind']=='original_five_registered_axis_and_css_attribute_reference_table'
    assert (boundary['source_data_row_count'],boundary['source_column_count'],boundary['source_header_cell_count'],boundary['source_separator_cells_are_syntax_only'])==(5,2,2,True)
    cursor=a;rows=[]
    for ordinal,line in enumerate(text[a:b].splitlines(keepends=True)):
        raw=line.rstrip('\r\n');match=re.fullmatch(r'\|([^|]*)\|([^|]*)\|',raw);assert match is not None
        cells=[]
        for col in range(2):
            lexeme=match[col+1];lo,hi=match.span(col+1);value=lexeme.strip(' ');left=lo+len(lexeme)-len(lexeme.lstrip(' '));right=hi-(len(lexeme)-len(lexeme.rstrip(' ')))
            assert value and '\t' not in lexeme and raw[left:right]==value
            cells.append({'source_cell_column_ordinal':col,'source_cell_lexeme_between_pipes_original':lexeme,'source_cell_content_without_ascii_delimiter_padding':value,
                'source_cell_span':span(text,cursor+lo,cursor+hi),'source_cell_content_span':span(text,cursor+left,cursor+right),'only_ascii_delimiter_padding_removed_for_content_field':True})
        role='original_header_row' if ordinal==0 else 'original_separator_syntax_only' if ordinal==1 else 'original_axis_css_reference_data_row'
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':raw,'source_row_span':span(text,cursor,cursor+len(raw)),
            'source_row_has_trailing_pipe_original':True,'source_following_line_ending_original':line[len(raw):],'source_cells_original_in_order':cells});cursor+=len(line)
    assert cursor==b and len(rows)==7
    assert [[c['source_cell_content_without_ascii_delimiter_padding'] for c in r['source_cells_original_in_order']] for r in rows]==[
        ['Axis & Abbreviation:','CSS attribute:'],['---','---'],['Italic (ital)','font-style'],['Optical size (opsz)','font-optical-sizing'],['Slant (slnt)','font-style'],['Weight (wght)','font-weight'],['Width (wdth)','font-stretch']]
    original={'source_table_role':boundary['kind'],'source_table_span':s,'source_rows_original_in_order':rows};path=provenance['source_path']
    table={'sample_id':'gf-knowledge-source-reference-table-'+digest([path,original])[:24],**provenance,'source_article_ref':article_ref,**original,
        'source_heading_context_original':[]}
    table.update(source_table_or_css_executed=False,source_mapping_independently_validated_as_current_css_or_native_font_support=False)
    tr=ref(mf,'source-literal-tables.jsonl',table);parts=collections.defaultdict(list);parts['source-literal-tables.jsonl'].append(table)
    for source_row in rows:
        if source_row['source_row_role']=='original_separator_syntax_only':continue
        refs=[]
        for cell in source_row['source_cells_original_in_order']:
            row={'sample_id':'gf-knowledge-source-axis-css-cell-'+digest([tr,source_row['source_row_ordinal_including_header_separator'],cell])[:24],**provenance,
                'source_article_ref':article_ref,'source_table_ref':tr,'source_row_ordinal_including_header_separator':source_row['source_row_ordinal_including_header_separator'],
                'source_row_role':source_row['source_row_role'],**cell,'source_value_repaired_or_css_executed':False}
            parts['source-table-cells.jsonl'].append(row);refs.append(ref(mf,'source-table-cells.jsonl',row))
        if source_row['source_row_role']=='original_axis_css_reference_data_row':
            parts['source-axis-css-reference-rows.jsonl'].append({'sample_id':'gf-knowledge-source-axis-css-row-'+digest([tr,source_row,refs])[:24],**provenance,
                'source_article_ref':article_ref,'source_table_ref':tr,**source_row,'source_cell_refs_in_original_order':refs,
                'source_axis_and_css_attribute_values_original':[c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']],
                'source_mapping_is_author_reference_not_independent_current_browser_or_native_font_support':True})
    return parts,tr


def audit_feature_lines(text,boundary,provenance,article_ref,hold_ref,mf):
    s=boundary['source_span'];a,b=s['unicode_start'],s['unicode_end'];assert span(text,a,b)==s
    assert boundary['kind']=='original_open_type_feature_reference_lines_inside_inert_unlabelled_fence'
    assert boundary['source_fence_info_string_original']=='' and boundary['source_feature_line_count']==20 and boundary['reference_lines_are_not_executable_css'] is True
    raw=text[a:b];assert raw.startswith('```\n') and raw.endswith('\n```');lines=raw[4:-3].splitlines(keepends=True);assert len(lines)==20
    rows=[];refs=[];cursor=a+4
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n');name,separator,code=value.rpartition(' (');assert separator==' (' and code.endswith(')') and '(' not in name and '\n' not in name
        code=code[:-1];assert code and ')' not in code;code_start=len(name)+2
        original={'source_feature_line_ordinal':ordinal,'source_line_markup_original':value,'source_feature_name_original':name,'source_code_expression_original':code,
            'source_line_span':span(text,cursor,cursor+len(value)),'source_feature_name_span':span(text,cursor,cursor+len(name)),
            'source_code_expression_span':span(text,cursor+code_start,cursor+len(value)-1),'source_following_line_ending_original':line[len(value):],
            'source_range_expression_expanded_or_code_corrected':False}
        row={'sample_id':'gf-knowledge-open-type-feature-line-'+digest([hold_ref,original])[:24],**provenance,'source_article_ref':article_ref,
            'parent_inert_source_fence_hold_ref':hold_ref,**original,'literal_reference_data_only_not_executable_code':True,'native_font_feature_presence_or_valid_css_inferred':False}
        rows.append(row);refs.append(ref(mf,'source-open-type-feature-reference-rows.jsonl',row));cursor+=len(line)
    assert cursor==b-3
    assert [r['source_code_expression_original'] for r in rows]==['onum','lnum','tnum','zero','frac','sups','subs','ordn','smcp','c2sc','case','liga','dlig','hlig','calt','swsh','hist','ss01 to ss20','kern','locl']
    assert rows[12]['source_feature_name_original']=='Discretionary Ligatures'
    context={'sample_id':'gf-knowledge-open-type-feature-reference-context-'+digest([hold_ref,refs])[:24],**provenance,'source_article_ref':article_ref,
        'source_fence_span':s,'parent_inert_source_fence_hold_ref':hold_ref,'source_feature_line_refs_in_original_order':refs,
        'source_reference_role':boundary['kind'],'reference_text_copied_into_author_prose_or_code_executed':False}
    return {'source-open-type-feature-reference-rows.jsonl':rows,'source-feature-reference-contexts.jsonl':[context]},ref(mf,'source-feature-reference-contexts.jsonl',context)
