"""Independent original spatial table/cell/category-context reconstruction; no producer parser imports."""
from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest,span


def reconstruct(text,a,b,path,provenance,article_ref,manifest,heading_rows,occurrence_rows,figure_rows):
    ts=span(text,a,b);cursor=a;rows=[]
    for ordinal,line in enumerate(text[a:b].splitlines(keepends=True)):
        value=line.rstrip('\r\n');assert value.startswith('|') and value.endswith('|')
        tokens=value[1:-1].split('|');assert len(tokens)==6;position=cursor+1;cells=[]
        for column,token in enumerate(tokens):
            content=token.strip(' ');assert content and '\t' not in token;left=position+len(token)-len(token.lstrip(' '));right=position+len(token.rstrip(' '))
            cells.append({'source_cell_column_ordinal':column,'source_cell_lexeme_between_pipes_original':token,
                'source_cell_content_without_ascii_delimiter_padding':content,'source_cell_span':span(text,position,position+len(token)),
                'source_cell_content_span':span(text,left,right),'only_ascii_delimiter_padding_removed_for_content_field':True});position+=len(token)+1
        assert position==cursor+len(value);values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in cells]
        if ordinal==0:
            assert values==['Type of text:','Position:','Viewing angle:','Text state:','User’s state:','Examples:'];role='original_header_row'
        elif ordinal==1:assert values==['---']*6;role='original_separator_syntax_only'
        else:role='original_spatial_classification_data_row'
        rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':value,
            'source_row_span':span(text,cursor,cursor+len(value)),'source_row_has_trailing_pipe_original':True,
            'source_following_line_ending_original':line[len(value):],'source_cells_original_in_order':cells});cursor+=len(line)
    assert cursor==b and len(rows)==8;header=rows[0];headers=[c['source_cell_content_without_ascii_delimiter_padding'] for c in header['source_cells_original_in_order']]
    labels=[row['source_cells_original_in_order'][0]['source_cell_content_without_ascii_delimiter_padding'] for row in rows[2:]]
    assert len(set(labels))==6 and len(heading_rows)==6 and labels==['“'+h['title_markup_original']+'”' for h in heading_rows]
    bindings=[{'source_data_row_ordinal':i,'source_category_cell_value_original':labels[i],'source_heading_markup_original':h['title_markup_original'],
        'source_heading_span':h['source_span'],'source_relationship_is_original_classification_context_not_inferred_preference':True} for i,h in enumerate(heading_rows)]
    boundary={'source_path':path,'source_file_sha256':provenance['source_file_sha256'],'source_span':ts,
        'kind':'original_six_category_six_column_spatial_typography_classification','source_table_markup_original':text[a:b],
        'source_columns':6,'source_data_rows':6,'source_header_and_data_cells':42,'source_table_header_cells_original':headers,
        'source_data_first_column_values_original':labels,'separator_cells_are_markup_only':True,'reviewed_source_category_row_heading_bindings':bindings}
    cells=[];data=[];header_refs=[];row_refs=[]
    for source_row in [header]+rows[2:]:
        cell_refs=[]
        for cell in source_row['source_cells_original_in_order']:
            row={'sample_id':'gf-knowledge-source-table-cell-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,source_row['source_row_ordinal_including_header_separator'],cell])[:24],**provenance,
                'source_article_ref':article_ref,'source_table_span':ts,'source_row_ordinal_including_header_separator':source_row['source_row_ordinal_including_header_separator'],
                'source_row_role':source_row['source_row_role'],'source_column_header_original':headers[cell['source_cell_column_ordinal']],**cell,
                'source_cell_value_rewritten_or_multi_values_exploded':False,'independent_scientific_ontology_preference_or_native_truth_inferred':False}
            cells.append(row);cell_refs.append(ref(manifest,'source-table-cells.jsonl',row))
        if source_row['source_row_role']=='original_header_row':header_refs=cell_refs;continue
        raw_values=[c['source_cell_content_without_ascii_delimiter_padding'] for c in source_row['source_cells_original_in_order']]
        row={'sample_id':'gf-knowledge-original-spatial-classification-row-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,source_row])[:24],**provenance,
            'source_article_ref':article_ref,'source_table_span':ts,**{k:v for k,v in source_row.items() if k!='source_cells_original_in_order'},
            'source_data_row_ordinal':source_row['source_row_ordinal_including_header_separator']-2,'original_classification_cell_values_in_column_order':raw_values,
            'source_cell_refs_in_original_column_order':cell_refs,'source_classification_repaired_aliased_or_cartesian_expanded':False,
            'independent_visual_scientific_or_preference_truth_inferred':False}
        data.append(row);row_refs.append(ref(manifest,'source-spatial-classification-rows.jsonl',row))
    table={'sample_id':'gf-knowledge-original-spatial-classification-table-'+digest([provenance['source_repo'],provenance['source_revision'],path,ts,header_refs,row_refs])[:24],**provenance,
        'source_article_ref':article_ref,'source_table_role':boundary['kind'],'source_table_span':ts,'source_column_headers_original_in_order':headers,
        'source_header_row_original':{k:v for k,v in header.items() if k!='source_cells_original_in_order'},'source_header_cell_refs_in_original_column_order':header_refs,
        'source_separator_row_syntax_only_original':rows[1],'source_data_row_refs_in_original_order':row_refs,
        'source_table_or_link_text_executed':False,'source_categories_or_multi_values_normalized_or_exploded':False,'independent_visual_scientific_ontology_or_human_vote_inferred':False}
    tr=ref(manifest,'source-literal-tables.jsonl',table);contexts=[]
    for ordinal,(binding,heading) in enumerate(zip(bindings,heading_rows)):
        hs=heading['source_span'];hr=ref(manifest,'source-headings.jsonl',heading)
        body_refs=[ref(manifest,'knowledge-occurrences.jsonl',r) for r in occurrence_rows if r['source_path']==path and any(h['source_span']==hs for h in r['source_heading_context_original'])]
        figure_refs=[ref(manifest,'figure-source-associations.jsonl',r) for r in figure_rows if r['source_path']==path and any(h['source_span']==hs for h in r['source_heading_context_original'])]
        assert len(body_refs)==len(figure_refs)==1
        row={'sample_id':'gf-knowledge-original-spatial-category-context-'+digest([tr,row_refs[ordinal],binding,hr,body_refs,figure_refs])[:24],**provenance,
            'source_article_ref':article_ref,**binding,'source_table_ref':tr,'source_classification_row_ref':row_refs[ordinal],
            'source_category_header_cell_ref':header_refs[0],'source_category_cell_ref':data[ordinal]['source_cell_refs_in_original_column_order'][0],
            'source_heading_ref':hr,'source_complete_author_paragraph_refs_in_original_order':body_refs,'source_figure_refs_in_original_order':figure_refs,
            'source_table_quoted_label_and_heading_spelling_preserved':True,'source_label_rewritten_fuzzy_aliased_or_preference_rank_inferred':False,
            'independent_visual_classification_or_scientific_truth_inferred':False}
        contexts.append(row)
    return boundary,table,cells,data,contexts
