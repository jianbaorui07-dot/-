"""Inert original punctuation/colour fences, literal playground references and SVG/PNG metadata."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_readability_source import source_figure

BASE='cc-by-sa/knowledge/modules/introducing_type/'
FENCE_SCOPE='complete_original_punctuation_colour_html_css_fence_held_not_executed'
LIST_ROLE='original_six_variable_font_playground_reference_links_not_browser_instructions'


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|png)',relative):raise ValueError('Only inert article-qualified original SVG/PNG source refs are reviewed')
    return str(PurePosixPath(path).parent/relative)


def source_list(text,a,b,boundary):
    raw=text[a:b]
    if boundary['kind']!=LIST_ROLE or span(text,a,b)!=boundary['source_span'] or boundary['source_item_count']!=6 or boundary['source_lead_original'] is not None:raise ValueError('Keep the whole original six-reference playground list')
    lines=raw.splitlines(keepends=True);cursor=a;items=[]
    if len(lines)!=6:raise ValueError('Retain all six original source link labels')
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Keep original flat dash source markers')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],'source_indentation_spaces_original':0,
            'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_parent_item_ordinal_from_indentation':None,
            'source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+2,cursor+len(value)),
            'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Keep exact source reference-list bytes')
    return {'source_list_role':LIST_ROLE,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':None,'source_lead_span':None,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_punctuation_colour_article(text,holds,boundaries):
    blocks=original_blocks(text);available=set(blocks);fences={(m.start(),m.end()):m[1] for m in re.finditer(r'(?m)^```([^\r\n]*)\r?\n[\s\S]*?^```[ \t]*(?=\r?\n|$)',text)}
    held=set();lists={};used=set()
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end']
        if key in held or span(text,*key)!=s or key not in fences or hold['scope']!=FENCE_SCOPE or fences[key] not in ('html','css') or hold['source_fence_info_string_original']!=fences[key]:raise ValueError('Every source HTML/CSS fence must stay complete and inert with its original info string')
        held.add(key)
    if held!=set(fences):raise ValueError('No unreviewed source fence may enter original author prose')
    for boundary in boundaries:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in lists or span(text,*key)!=s:raise ValueError('Preserve one complete distinct reviewed source reference list')
        lists[key]=boundary
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));prose=[];headings=[];original_lists=[]
    if any(a<f.end() and f.start()<b for a,b in held for f in figures):raise ValueError('Whole source code gaps cannot consume figure records')
    for a,b in blocks:
        if any(a<hi and lo<b for lo,hi in held) or any(a<f.end() and f.start()<b for f in figures):continue
        raw=text[a:b];h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in lists:original_lists.append(source_list(text,a,b,lists[a,b]));used.add((a,b))
        elif h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed code/list/quote/comment/media cannot become author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if used!=set(lists):raise ValueError('Consume each complete original source list exactly once')
    return prose,headings,[source_figure(text,f) for f in figures],original_lists
