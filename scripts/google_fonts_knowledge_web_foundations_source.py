"""Inert web-font source structures, separate interleaved scenarios and literal nested lists."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure

BASE='cc-by-sa/knowledge/modules/using_type/'
FENCE_SCOPE='complete_original_web_font_html_css_or_unlabelled_fence_held_not_executed'
COMMENT_SCOPE='complete_original_web_font_editorial_comment_block_held_not_executed'
LIST_COUNTS={'original_font_manager_reference_list_with_lead':7,'original_html_block_element_names':5,
    'original_html_inline_element_names':4,'original_five_browser_loading_steps_and_two_source_indented_font_arrival_branches':7}


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg',relative):
        raise ValueError('Keep one inert exact source article-qualified SVG reference, never open it')
    return str(PurePosixPath(path).parent/relative)


def source_list(text,a,b,boundary):
    role=boundary['kind'];raw=text[a:b];lead=boundary['source_lead_original']
    if role not in LIST_COUNTS or span(text,a,b)!=boundary['source_span'] or boundary['source_item_count']!=LIST_COUNTS[role]:raise ValueError('Unknown or incomplete reviewed original source list')
    lines=raw.splitlines(keepends=True);cursor=a;lead_span=None
    if role=='original_font_manager_reference_list_with_lead':
        if lead!='Here are some popular font managers:' or lines[0].rstrip('\r\n')!=lead:raise ValueError('Keep the exact unblanked source font-manager lead')
        lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:]
    elif lead is not None:raise ValueError('Other source lists have no in-block lead')
    if len(lines)!=LIST_COUNTS[role]:raise ValueError('Retain every original list item line')
    items=[]
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n');m=re.fullmatch(r'( *)([0-9]+\.|[-*]) ([^\r\n]+)',value)
        if m is None or not m[3].strip():raise ValueError('Unreviewed source list marker/empty line')
        indent=len(m[1]);marker=m[2];parent=None
        if role=='original_five_browser_loading_steps_and_two_source_indented_font_arrival_branches':
            if ordinal<5:
                if indent!=0 or marker!=str(ordinal+1)+'.':raise ValueError('Preserve original five numbered loading steps')
            else:
                if indent!=4 or marker!='-':raise ValueError('Preserve only the two original four-space branch items')
                parent=4
        elif indent!=0 or marker!=('-' if lead is not None else '*'):raise ValueError('Keep original flat font-manager or HTML-element list markers')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':m[3],
            'source_indentation_spaces_original':indent,'source_marker_lexeme_original':marker,'source_explicit_number_original':marker[:-1] if marker.endswith('.') else None,
            'source_parent_item_ordinal_from_indentation':parent,'source_item_span':span(text,cursor,cursor+len(value)),
            'source_item_text_span':span(text,cursor+m.start(3),cursor+m.end(3)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Retain complete original source list line endings')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':lead,'source_lead_span':lead_span,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_web_article(text,holds,boundaries,scenario_boundaries):
    blocks=original_blocks(text);available=set(blocks);fences={(m.start(),m.end()):m[1] for m in re.finditer(r'(?m)^```([^\r\n]*)\r?\n[\s\S]*?^```[ \t]*(?=\r?\n|$)',text)}
    held=set();held_fences=set();lists={};scenarios={};consumed_lists=set();consumed_scenarios=set()
    for h in holds:
        s=h['source_span'];key=(s['unicode_start'],s['unicode_end']);scope=h['scope']
        if key in held or span(text,*key)!=s:raise ValueError('Changed or duplicated original source exclusion interval')
        if scope==FENCE_SCOPE:
            if key not in fences or fences[key] not in ('','html','css') or h['source_fence_info_string_original']!=fences[key]:raise ValueError('Keep each complete HTML/CSS/unlabelled fence and its exact empty-or-literal info string')
            held_fences.add(key)
        elif scope==COMMENT_SCOPE:
            if key not in available or not text[key[0]:key[1]].startswith('[//]:'):raise ValueError('Keep the whole original editorial comment block')
        else:raise ValueError('Unreviewed original source code/comment scope')
        held.add(key)
    if held_fences!=set(fences):raise ValueError('Every complete source fence must remain inert outside prose')
    for boundary in boundaries:
        s=boundary['source_span'];key=(s['unicode_start'],s['unicode_end'])
        if key not in available or key in lists or span(text,*key)!=s:raise ValueError('One complete distinct original contiguous list is required')
        lists[key]=boundary
    for boundary in scenario_boundaries:
        s=boundary['source_span'];key=(s['unicode_start'],s['unicode_end']);raw=text[key[0]:key[1]];number=boundary['source_explicit_number_original']
        if key not in available or key in scenarios or key in lists or span(text,*key)!=s or boundary['kind']!='original_variable_font_app_support_scenario_item' or number not in ('1','2','3','4') or not raw.startswith(number+'. ') or '\n' in raw:
            raise ValueError('Keep each complete original separately numbered support scenario; figures are separate gaps')
        scenarios[key]=boundary
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));standalone=[]
    if any(f.start()<b and a<f.end() for f in figures for a,b in held):raise ValueError('Source code/comment hold cannot consume a source figure')
    for a,b in blocks:
        if any(a<f.end() and f.start()<b for f in figures) or any(a<hi and lo<b for lo,hi in held):continue
        if text[a:b].startswith('!['):
            m=re.compile(r'!\[[^\]\r\n]*\]\(images/[a-zA-Z0-9._-]+\.svg\)').fullmatch(text,a,b)
            if m is None:raise ValueError('Only one complete inert standalone source SVG reference is reviewed')
            standalone.append(m)
    image_intervals={(m.start(),m.end()) for m in standalone};prose=[];headings=[];literal_lists=[];items=[]
    for a,b in blocks:
        if any(a<hi and lo<b for lo,hi in held) or any(a<f.end() and f.start()<b for f in figures) or (a,b) in image_intervals:continue
        raw=text[a:b];h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in lists:
            literal_lists.append(source_list(text,a,b,lists[a,b]));consumed_lists.add((a,b))
        elif (a,b) in scenarios:
            boundary=scenarios[a,b];number=boundary['source_explicit_number_original'];prefix=number+'. '
            items.append({'source_scenario_kind':boundary['kind'],'source_explicit_number_original':number,'source_marker_lexeme_original':number+'.',
                'source_item_markup_original':raw,'source_item_text_original':raw[len(prefix):],'source_span':span(text,a,b),
                'source_item_text_span':span(text,a+len(prefix),b),'source_scenario_number_is_original_order_not_human_rank':True});consumed_scenarios.add((a,b))
        elif h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed source code/comment/media/list/scenario cannot become author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(lists)!=consumed_lists or set(scenarios)!=consumed_scenarios:raise ValueError('Consume all original contiguous lists and separate scenario items exactly once')
    images=[original_figure(text,m) for m in figures]+[{**original_figure(text,m),'source_reference_syntax_original':'standalone_markdown_image'} for m in standalone]
    images.sort(key=lambda r:r['source_figure_span']['unicode_start'])
    return prose,headings,images,literal_lists,items
