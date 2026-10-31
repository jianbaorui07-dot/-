"""Original variable-axis/size/curve source conditions, whole external quote gaps and literal lists."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks, original_figure

BASE='cc-by-sa/knowledge/modules/using_type/'
HOLD_SCOPES={'complete_original_indented_editorial_todo_comment_held_not_executed',
    'complete_paragraph_with_external_w3c_reference_pixel_definition_quotation_held',
    'complete_paragraph_with_external_w3c_backwards_compatibility_quotation_held'}
LIST_COUNTS={'original_four_parametric_positive_negative_x_y_parameters':4,
    'original_five_curved_path_typesetting_recommendations':5,
    'original_six_sizing_considerations_with_source_lead_and_inert_external_action_words':6}


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.(?:svg|jpg)',relative):
        raise ValueError('Only inert exact article-qualified SVG/JPG source metadata is reviewed')
    return str(PurePosixPath(path).parent/relative)


def original_axis_size_list(text,a,b,boundary):
    role=boundary['kind'];lead=boundary['source_lead_original'];raw=text[a:b]
    if role not in LIST_COUNTS or boundary['source_item_count']!=LIST_COUNTS[role] or boundary['source_span']!=span(text,a,b):
        raise ValueError('Keep a complete reviewed original source list and item cardinality')
    lines=raw.splitlines(keepends=True);cursor=a;lead_span=None
    if role=='original_six_sizing_considerations_with_source_lead_and_inert_external_action_words':
        if lead is None or lines[0].rstrip('\r\n')!=lead:raise ValueError('Keep the whole original sizing-consideration lead')
        lead_span=span(text,cursor,cursor+len(lead));cursor+=len(lines[0]);lines=lines[1:];markers=['-']*6
    else:
        if lead is not None:raise ValueError('Original numbered parameter/curve lists have no in-block lead')
        markers=[str(i)+'.' for i in range(1,LIST_COUNTS[role]+1)]
    if len(lines)!=len(markers):raise ValueError('Every original literal item and source marker must remain')
    items=[]
    for ordinal,(line,marker) in enumerate(zip(lines,markers)):
        value=line.rstrip('\r\n');prefix=marker+' '
        if not value.startswith(prefix) or not value[len(prefix):].strip():raise ValueError('Do not reorder/renumber/drop original source items')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[len(prefix):],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':marker,'source_explicit_number_original':marker[:-1] if marker.endswith('.') else None,
            'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(value)),
            'source_item_text_span':span(text,cursor+len(prefix),cursor+len(value)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Retain exact original list line endings and full interval')
    return {'source_list_role':role,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':lead,'source_lead_span':lead_span,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_axes_size_article(text,holds,boundaries):
    blocks=original_blocks(text);available=set(blocks);held=set();approved={};consumed=set()
    for h in holds:
        s=h['source_span'];key=(s['unicode_start'],s['unicode_end']);scope=h['scope']
        if key not in available or key in held or span(text,*key)!=s or scope not in HOLD_SCOPES:
            raise ValueError('The complete original external-quote or indented-comment paragraph remains a distinct exact source gap')
        raw=text[s['unicode_start']:s['unicode_end']]
        if scope=='complete_original_indented_editorial_todo_comment_held_not_executed' and (not raw.startswith(' [//]:') or h['attribution_original'] is not None):
            raise ValueError('Keep the exact original one-space-indented TODO; never strip it into an operation')
        if scope=='complete_paragraph_with_external_w3c_reference_pixel_definition_quotation_held' and ('a reference pixel as “' not in raw or h['attribution_original']!='W3C specification'):
            raise ValueError('Keep the complete exact attributed reference-pixel quotation paragraph')
        if scope=='complete_paragraph_with_external_w3c_backwards_compatibility_quotation_held' and ('W3C’s own explanation' not in raw or h['attribution_original']!='W3C explanation'):
            raise ValueError('Keep the complete exact attributed backwards-compatibility quotation paragraph')
        held.add(key)
    for boundary in boundaries:
        s=boundary['source_span'];key=(s['unicode_start'],s['unicode_end'])
        if key not in available or key in approved or key in held or span(text,*key)!=s:raise ValueError('Original source list must occupy one unique whole block')
        approved[key]=boundary
    figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));prose=[];headings=[];lists=[]
    if any(f.start()<b and a<f.end() for f in figures for a,b in held):raise ValueError('A source quote/comment hold cannot consume a figure')
    for a,b in blocks:
        if (a,b) in held or any(a<f.end() and f.start()<b for f in figures):continue
        raw=text[a:b];h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in approved:
            lists.append(original_axis_size_list(text,a,b,approved[a,b]));consumed.add((a,b))
        elif h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:
            raise ValueError('Unknown quote/comment/code/list/table/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(approved)!=consumed:raise ValueError('Consume every exact original source list once')
    return prose,headings,[original_figure(text,f) for f in figures],lists
