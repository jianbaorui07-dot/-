"""Independent source-line/regex reconstruction of original table syntax and every typed cell/row."""
import collections
import re

from validate_google_fonts_knowledge import ref
from validate_uswds_font_metadata import digest, sha, span


def audit_table(text, boundary, repo, revision, path, provenance, article_ref, manifest):
    ts = boundary['source_span']; a,b = ts['unicode_start'],ts['unicode_end']; assert span(text,a,b) == ts
    assert boundary['kind'] == 'original_language_code_description_category_reference_table' and boundary['original_columns'] == 3
    source_rows = []; offset = a
    for ordinal, line in enumerate(text[a:b].splitlines(keepends=True)):
        original = line.rstrip('\r\n'); matches = list(re.finditer(r'\|([^|]*)',original)); assert original.startswith('|')
        trailing = original.endswith('|')
        if trailing: assert matches[-1][1] == ''; matches = matches[:-1]
        assert len(matches) == 3; cells = []
        for column,m in enumerate(matches):
            lexeme=m[1]; assert lexeme.strip(' ') and '\t' not in lexeme
            ca=m.start(1)+len(lexeme)-len(lexeme.lstrip(' ')); cb=m.end(1)-len(lexeme)+len(lexeme.rstrip(' '))
            cells.append({'source_cell_column_ordinal':column,'source_cell_lexeme_between_pipes_original':lexeme,
                'source_cell_content_without_ascii_delimiter_padding':lexeme.strip(' '),'source_cell_span':span(text,offset+m.start(1),offset+m.end(1)),
                'source_cell_content_span':span(text,offset+ca,offset+cb),'only_ascii_delimiter_padding_removed_for_content_field':True})
        role='original_header_row' if ordinal==0 else 'original_separator_syntax_only' if ordinal==1 else 'original_language_reference_data_row'
        source_rows.append({'source_row_ordinal_including_header_separator':ordinal,'source_row_role':role,'source_row_markup_original':original,
            'source_row_span':span(text,offset,offset+len(original)),'source_row_has_trailing_pipe_original':trailing,
            'source_following_line_ending_original':line[len(original):],'source_cells_original_in_order':cells});offset+=len(line)
    assert offset==b and len(source_rows)==boundary['original_data_rows']+2
    header,separator=source_rows[:2];values=lambda row:[c['source_cell_content_without_ascii_delimiter_padding'] for c in row['source_cells_original_in_order']]
    assert values(header)==['Code','Description','Category'] and values(separator)==['---']*3
    data=source_rows[2:];assert len({values(row)[0] for row in data})==len(data)==77
    assert {values(row)[0] for row in data if not row['source_row_has_trailing_pipe_original']}=={'ja','ko','zh-Hans'}
    assert next(values(row) for row in data if values(row)[0]=='iw')==['iw','Hebrew','Latin or Latin-like']
    assert next(values(row) for row in data if values(row)[0]=='am')==['am','Amharic','Latin or Latin-like']
    categories=collections.Counter(values(row)[2] for row in data)
    assert dict(categories)==boundary['original_category_row_counts_not_verified_language_truth']
    groups=collections.defaultdict(list);headers=values(header);header_refs=[];row_refs=[];by_category=collections.defaultdict(list);missing=[]
    for original_row in [header]+data:
        refs=[]
        for cell in original_row['source_cells_original_in_order']:
            record={'sample_id':'gf-knowledge-source-table-cell-'+digest([repo,revision,path,ts,original_row['source_row_ordinal_including_header_separator'],cell])[:24],
                **provenance,'source_article_ref':article_ref,'source_table_span':ts,'source_row_ordinal_including_header_separator':original_row['source_row_ordinal_including_header_separator'],
                'source_row_role':original_row['source_row_role'],'source_column_header_original':headers[cell['source_cell_column_ordinal']],**cell,
                'source_code_category_or_language_description_repaired':False,'independent_language_metadata_or_current_noto_truth_inferred':False}
            groups['source-table-cells.jsonl'].append(record);refs.append(ref(manifest,'source-table-cells.jsonl',record))
        if original_row is header:header_refs=refs;continue
        content=values(original_row)
        record={'sample_id':'gf-knowledge-original-language-reference-row-'+digest([repo,revision,path,ts,original_row])[:24],**provenance,
            'source_article_ref':article_ref,'source_table_span':ts,**{k:v for k,v in original_row.items() if k!='source_cells_original_in_order'},
            'source_data_row_ordinal':original_row['source_row_ordinal_including_header_separator']-2,
            'original_code_description_category_content_in_column_order':content,'source_cell_refs_in_original_column_order':refs,
            'source_code_or_classification_corrected_or_aliased':False,'independent_language_metadata_current_noto_truth_or_human_vote_inferred':False}
        groups['source-language-reference-rows.jsonl'].append(record);rr=ref(manifest,'source-language-reference-rows.jsonl',record);row_refs.append(rr);by_category[content[2]].append(rr)
        if not original_row['source_row_has_trailing_pipe_original']:missing.append({'source_row_ordinal_including_header_separator':original_row['source_row_ordinal_including_header_separator'],'source_row_span':original_row['source_row_span']})
    assert missing==boundary['source_rows_missing_trailing_pipe']
    record={'sample_id':'gf-knowledge-original-language-reference-table-'+digest([repo,revision,path,ts,header_refs,row_refs])[:24],**provenance,
        'source_article_ref':article_ref,'source_table_role':boundary['kind'],'source_table_span':ts,'source_column_headers_original_in_order':headers,
        'source_header_row_original':{k:v for k,v in header.items() if k!='source_cells_original_in_order'},'source_header_cell_refs_in_original_column_order':header_refs,
        'source_separator_row_syntax_only_original':separator,'source_data_row_refs_in_original_order':row_refs,'source_rows_missing_trailing_pipe_preserved':missing,
        'source_table_or_link_text_executed':False,'source_codes_or_category_labels_normalized':False,'independent_language_truth_font_readiness_or_vote_inferred':False}
    groups['source-literal-tables.jsonl'].append(record);tr=ref(manifest,'source-literal-tables.jsonl',record)
    for category,refs in by_category.items():
        groups['source-language-category-index.jsonl'].append({'sample_id':'gf-knowledge-original-language-category-index-'+digest([tr,category,refs])[:24],
            'source_table_ref':tr,'source_literal_category_original':category,'source_category_column_header_cell_ref':header_refs[2],
            'original_language_row_refs_in_source_order':refs,'declared_category_row_count':len(refs),'source_category_is_original_author_annotation_only':True,
            'verified_global_language_ontology_or_new_font_design_or_human_vote_inferred':False})
    return dict(groups),tr
