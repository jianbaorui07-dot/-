"""Original introducing_type headings, lists and one explicit inactive-comment/list adjacency."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/introducing_type/'
COMMENT_SCOPE='original_inactive_editorial_classification_comment_line_not_a_genre_item_or_instruction'
LISTS={'original_common_latin_genre_classification_terms':(4,'-'),'original_overlap_prone_latin_genre_terms':(3,'-'),
    'original_historical_serif_classification_terms_after_inactive_comment':(3,'-'),'original_historical_sans_serif_classification_terms':(3,'-'),
    'original_five_typeface_design_brief_questions':(5,'*'),'original_five_type_design_bibliography_entries_not_book_content_or_fetch_instructions':(5,'-')}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or len(native)!=len(set(native)) or len(native)!=11:
        raise ValueError('Require the exact absent introducing_type module and eleven unique original lesson fields')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.svg',relative):
        raise ValueError('Keep exact source-qualified SVG metadata without requesting native bytes')
    return str(PurePosixPath(path).parent/relative)


def source_list(text,boundary):
    s=boundary['source_span'];a,b=s['unicode_start'],s['unicode_end'];role=boundary['kind']
    if role not in LISTS or span(text,a,b)!=s or boundary['source_lead_original'] is not None:raise ValueError('Only exact reviewed original flat source lists are supported')
    count,marker=LISTS[role]
    if (boundary['source_item_count'],boundary['source_item_marker_original'])!=(count,marker):raise ValueError('Keep source list count and dash/star syntax')
    raw=text[a:b];lines=raw.splitlines(keepends=True);cursor=a;items=[]
    if len(lines)!=count:raise ValueError('Retain every complete original list item line')
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n');prefix=marker+' '
        if not value.startswith(prefix) or not value[len(prefix):].strip():raise ValueError('No nested or missing source item was reviewed')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[len(prefix):],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':marker,'source_explicit_number_original':None,'source_parent_item_ordinal_from_indentation':None,
            'source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+len(prefix),cursor+len(value)),
            'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Retain trailing spaces and exact original source list line endings')
    return {'source_list_role':role,'source_span':s,'source_list_markup_original':raw,'source_lead_original':None,'source_lead_span':None,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_introducing_article(text,holds,boundaries,adjacent_boundaries,html_heading_boundaries):
    blocks=original_blocks(text);available=set(blocks);adjacent={};comment_keys=set();sublist_keys=set();lists={};html={};used_lists=set();used_html=set();used_adjacent=set()
    for boundary in adjacent_boundaries:
        sp=boundary['source_block_span'];key=sp['unicode_start'],sp['unicode_end'];cs=boundary['source_comment_span'];ls=boundary['source_following_unblanked_complete_list_span']
        ca,cb,la,lb=cs['unicode_start'],cs['unicode_end'],ls['unicode_start'],ls['unicode_end']
        if key not in available or key in adjacent or span(text,*key)!=sp or span(text,ca,cb)!=cs or span(text,la,lb)!=ls or ca!=key[0] or lb!=key[1] or text[cb:la]!=boundary['source_separator_original'] or boundary['source_separator_original']!='\n':
            raise ValueError('Keep one exact original comment-line/newline/following-complete-list boundary without dropping either part')
        if text[ca:cb]!=boundary['source_comment_markup_original'] or boundary['source_comment_markup_original']!='[//]: # (Didone / modern)' or not text[la:lb].startswith('- '):
            raise ValueError('The original inactive classification comment is not an active genre item')
        adjacent[key]=boundary;comment_keys.add((ca,cb));sublist_keys.add((la,lb))
    actual_holds=set()
    for h in holds:
        sp=h['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in comment_keys or key in actual_holds or span(text,*key)!=sp or h['scope']!=COMMENT_SCOPE or text[key[0]:key[1]]!=h['source_comment_markup_original']:
            raise ValueError('Only the exact reviewed inactive comment line is a provenance gap')
        actual_holds.add(key)
    if actual_holds!=comment_keys:raise ValueError('Every adjacent editorial comment needs an explicit inactive source hold')
    for boundary in boundaries:
        sp=boundary['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in available|sublist_keys or key in lists or span(text,*key)!=sp:raise ValueError('Keep each whole source list or explicitly reviewed adjacent sublist once')
        lists[key]=boundary
    if not sublist_keys<=lists.keys():raise ValueError('The list immediately following the comment cannot be dropped')
    for boundary in html_heading_boundaries:
        sp=boundary['source_span'];key=sp['unicode_start'],sp['unicode_end'];raw=text[key[0]:key[1]];m=re.fullmatch(r'<h2>([^<>\r\n]+)</h2>',raw)
        if key not in available or key in html or span(text,*key)!=sp or m is None or boundary['source_heading_level']!=2 or boundary['source_heading_title_original']!=m[1] or boundary['source_heading_markup_original']!=raw or boundary['source_html_or_dom_executed'] is not False:
            raise ValueError('Only a closed literal source h2 heading is reviewed; never parse or execute arbitrary HTML')
        html[key]=boundary
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));prose=[];headings=[];source_lists=[]
    for a,b in blocks:
        if any(a<f.end() and f.start()<b for f in figures):continue
        raw=text[a:b];md=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in adjacent:
            boundary=adjacent[a,b];sp=boundary['source_following_unblanked_complete_list_span'];key=sp['unicode_start'],sp['unicode_end']
            source_lists.append(source_list(text,lists[key]));used_lists.add(key);used_adjacent.add((a,b))
        elif (a,b) in lists:source_lists.append(source_list(text,lists[a,b]));used_lists.add((a,b))
        elif (a,b) in html:
            boundary=html[a,b];headings.append({'level':2,'title_markup_original':boundary['source_heading_title_original'],'source_span':boundary['source_span'],
                'source_heading_storage_kind_original':'literal_html_h2','source_heading_markup_original':raw,'source_html_or_dom_executed':False});used_html.add((a,b))
        elif md:headings.append({'level':len(md[1]),'title_markup_original':md[2],'source_span':span(text,a,b),'source_heading_storage_kind_original':'markdown_atx','source_heading_markup_original':raw,'source_html_or_dom_executed':False})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed HTML/comment/list/quote/media cannot become source author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(lists)!=used_lists or set(html)!=used_html or set(adjacent)!=used_adjacent:raise ValueError('Consume every source list/heading/adjacency exactly once')
    return prose,headings,[original_figure(text,f) for f in figures],source_lists
