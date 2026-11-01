"""Independent reported variable/static source-table reconstruction, including literal empty header cells."""
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest,span


def reconstruct(text,a,b,path,provenance,article_ref,manifest):
    ts=span(text,a,b);position=a;rows=[]
    for ordinal,line in enumerate(text[a:b].splitlines(keepends=True)):
        value=line.rstrip('\r\n');assert value.startswith('|') and value.endswith('|');tokens=value[1:-1].split('|');assert len(tokens)==5;cursor=position+1;cells=[]
        for column,token in enumerate(tokens):
            content=token.strip(' ');empty=content=='';assert '\t' not in token and (not empty or (ordinal,column)==(0,0))
            left=cursor+len(token)-len(token.lstrip(' '));right=left+len(content)
            cells.append({'source_cell_column_ordinal':column,'source_cell_lexeme_between_pipes_original':token,
                'source_cell_content_without_ascii_delimiter_padding':content,'source_cell_span':span(text,cursor,cursor+len(token)),
                'source_cell_content_span':span(text,left,right),'source_cell_is_literal_empty_header':empty,'only_ascii_delimiter_padding_removed_for_content_field':True});cursor+=len(token)+1
        assert cursor==position+len(value);values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal==0:
            assert values==['','w/ static fonts','w/ variable fonts','total savings','% savings'];role='original_header_row'
        elif ordinal==1:assert values==[':--']*5;role='original_separator_alignment_syntax_only'
        else:role='original_reported_benchmark_data_row'
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':value,
            'source_row_span':span(text,position,position+len(value)),'source_row_has_trailing_pipe_original':True,
            'source_following_line_ending_original':line[len(value):],'source_cells_original_in_order':cells});position+=len(line)
    assert position==b and len(rows)==7
    assert [r['source_cells_original_in_order'][0]['source_cell_content_without_ascii_delimiter_padding'] for r in rows[2:]]==['# of font files','Total file size','Transfer time','Additional latency','Total load time']
    header=rows[0];headers=[c['source_cell_content_without_ascii_delimiter_padding'] for c in header['source_cells_original_in_order']]
    boundary={'source_path':path,'source_file_sha256':provenance['source_file_sha256'],'source_span':ts,
        'kind':'original_variable_static_benchmark_palette_five_row_five_column_source_table','source_table_markup_original':text[a:b],
        'source_columns':5,'source_data_rows':5,'source_header_and_data_cells':30,'source_header_content_original':headers,
        'source_empty_header_column_ordinals_original':[0],'source_separator_markers_original':[':--']*5,
        'source_values_are_reported_estimates_not_local_measurements':True,'source_numbers_recomputed_or_savings_repaired':False}
    cells=[];data=[];header_refs=[];data_refs=[]
    for source_row in [header]+rows[2:]:
        cell_refs=[]
        for cell in source_row['source_cells_original_in_order']:
            row={'sample_id':'gf-knowledge-source-table-cell-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,source_row['source_row_ordinal_including_header_separator'],cell])[:24],**provenance,
                'source_article_ref':article_ref,'source_table_span':ts,'source_row_ordinal_including_header_separator':source_row['source_row_ordinal_including_header_separator'],
                'source_row_role':source_row['source_row_role'],'source_column_header_original':headers[cell['source_cell_column_ordinal']],**cell,
                'source_reported_value_recomputed_or_corrected':False,'source_empty_header_imputed_or_renamed':False,'local_font_measurement_or_preference_truth_inferred':False}
            cells.append(row);cell_refs.append(ref(manifest,'source-table-cells.jsonl',row))
        if source_row['source_row_role']=='original_header_row':header_refs=cell_refs;continue
        row={'sample_id':'gf-knowledge-original-reported-benchmark-row-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,source_row])[:24],**provenance,
            'source_article_ref':article_ref,'source_table_span':ts,**{k:v for k,v in source_row.items() if k!='source_cells_original_in_order'},
            'source_data_row_ordinal':source_row['source_row_ordinal_including_header_separator']-2,
            'original_reported_cell_contents_in_column_order':[c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']],
            'source_cell_refs_in_original_column_order':cell_refs,'source_sizes_times_percentages_recomputed_or_repaired':False,
            'local_performance_measurement_native_asset_or_preference_truth_inferred':False}
        data.append(row);data_refs.append(ref(manifest,'source-reported-benchmark-data-rows.jsonl',row))
    table={'sample_id':'gf-knowledge-original-reported-benchmark-table-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,header_refs,data_refs])[:24],**provenance,
        'source_article_ref':article_ref,'source_table_role':boundary['kind'],'source_table_span':ts,'source_column_headers_original_in_order':headers,
        'source_header_row_original':{k:v for k,v in header.items() if k!='source_cells_original_in_order'},'source_header_cell_refs_in_original_column_order':header_refs,
        'source_separator_alignment_row_syntax_only_original':rows[1],'source_reported_data_row_refs_in_original_order':data_refs,
        'source_empty_header_replaced_with_label_or_null':False,'source_reported_numbers_are_locally_measured_or_recomputed':False,
        'source_table_or_external_font_url_executed':False,'source_benchmark_scenario_is_human_preference_rank':False}
    return boundary,table,cells,data
