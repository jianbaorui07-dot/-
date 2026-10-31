"""Original typographic-feature prose and separate author-opinion footnote source markers."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure

BASE='cc-by-sa/knowledge/modules/introducing_type/'
COMMENT_SCOPE='complete_original_typographic_features_editorial_comment_block_held_not_executed'
LISTS={'original_three_external_open_type_reference_links_not_fetch_instructions':3,'original_four_numbered_numeral_variant_descriptions_not_human_ranks':4}


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.svg',relative):raise ValueError('Keep one inert original article-qualified SVG source reference')
    return str(PurePosixPath(path).parent/relative)


def source_list(text,a,b,boundary):
    role=boundary['kind'];raw=text[a:b]
    if role not in LISTS or span(text,a,b)!=boundary['source_span'] or boundary['source_item_count']!=LISTS[role] or boundary['source_lead_original'] is not None:raise ValueError('Keep one complete original variant/reference list')
    numbered=role=='original_four_numbered_numeral_variant_descriptions_not_human_ranks';marker='source_explicit_numbers_1_to_4' if numbered else '-'
    if boundary['source_item_marker_original']!=marker:raise ValueError('Preserve original numeric or dash source markers')
    lines=raw.splitlines(keepends=True);cursor=a;items=[]
    if len(lines)!=LISTS[role]:raise ValueError('Retain every complete source item line')
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n');lexeme=str(ordinal+1)+'.' if numbered else '-';prefix=lexeme+' '
        if not value.startswith(prefix) or not value[len(prefix):].strip():raise ValueError('Keep original flat marker sequence and text without invented ranks')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[len(prefix):],'source_indentation_spaces_original':0,
            'source_marker_lexeme_original':lexeme,'source_explicit_number_original':str(ordinal+1) if numbered else None,'source_parent_item_ordinal_from_indentation':None,
            'source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+len(prefix),cursor+len(value)),
            'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Retain complete source list bytes and line endings')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':None,'source_lead_span':None,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def checked_opinion_source(text,boundary):
    s=boundary['source_footnote_span'];a,b=s['unicode_start'],s['unicode_end'];raw=text[a:b]
    if span(text,a,b)!=s or (a,b) not in set(original_blocks(text)) or raw!=boundary['source_footnote_markup_original'] or not raw.startswith('_*It’s a personal frustration of your author') or not raw.endswith('_'):
        raise ValueError('Keep the entire original italic-marked author-personal-opinion footnote as one source paragraph')
    if boundary['kind']!='original_author_personal_opinion_italic_naming_footnote_not_rater_vote' or boundary['source_marker_lexeme_original']!='*' or boundary['source_italic_markup_lexeme_original']!='_' or boundary['source_author_opinion_rewritten_or_generalized'] is not False:
        raise ValueError('The explicit source author opinion is not a human rater vote or generalized rule')
    body=boundary['source_in_body_marker_span'];foot=boundary['source_footnote_marker_span'];ma,mb=body['unicode_start'],body['unicode_end']
    if mb!=ma+1 or text[ma:mb]!='*' or span(text,ma,mb)!=body or text[max(0,ma-len('regular italic')):mb]!='regular italic*' or foot!=span(text,a+1,a+2):
        raise ValueError('Bind both exact original star markers without changing source markup or using another asterisk')
    return boundary


def structured_features_article(text,holds,boundaries):
    blocks=original_blocks(text);available=set(blocks);held=set();lists={};used=set()
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in held or span(text,*key)!=s or hold['scope']!=COMMENT_SCOPE or not text[key[0]:key[1]].startswith('[//]:'):raise ValueError('Keep each complete source editorial comment inactive outside author prose')
        held.add(key)
    for boundary in boundaries:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in held or key in lists or span(text,*key)!=s:raise ValueError('Keep one complete distinct reviewed source list block')
        lists[key]=boundary
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));standalone=[]
    for a,b in blocks:
        if (a,b) in held or any(a<f.end() and f.start()<b for f in figures):continue
        if text[a:b].startswith('!['):
            m=re.compile(r'!\[[^\]\r\n]*\]\(images/[A-Za-z0-9._-]+\.svg\)').fullmatch(text,a,b)
            if m is None:raise ValueError('Keep one whole inert original standalone SVG source image')
            standalone.append(m)
    image_keys={(m.start(),m.end()) for m in standalone};prose=[];headings=[];original_lists=[]
    for a,b in blocks:
        if (a,b) in held or (a,b) in image_keys or any(a<f.end() and f.start()<b for f in figures):continue
        raw=text[a:b];h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in lists:original_lists.append(source_list(text,a,b,lists[a,b]));used.add((a,b))
        elif h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed comment/code/list/quote/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if used!=set(lists):raise ValueError('Consume each original list once without source reclassification')
    images=[original_figure(text,m) for m in figures]+[{**original_figure(text,m),'source_reference_syntax_original':'standalone_markdown_image'} for m in standalone]
    images.sort(key=lambda r:r['source_figure_span']['unicode_start'])
    return prose,headings,images,original_lists
