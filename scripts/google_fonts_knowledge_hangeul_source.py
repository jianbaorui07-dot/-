"""Bounded original Hangeul design prose, complete scholarly quote gaps and bibliography provenance."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/designing_hangeul/'
QUOTE_SCOPE='complete_original_paragraph_with_inline_external_scholarly_quotation_provenance_only'
BIB_ROLE='original_bibliography_references_provenance_only_not_author_prose'
QUOTES={'instrument of social control':'Coulmas, 1989','one of the great intellectual achievements':'Sampson, 2015','writing was a mystery':'Coulmas, 1989'}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or len(native)!=len(set(native)) or len(native)!=5 or native!=selected:
        raise ValueError('Require the exact absent Hangeul module and all five unique original lesson fields in native order')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.svg',relative):
        raise ValueError('Only exact inert original Hangeul SVG metadata is reviewed')
    return str(PurePosixPath(path).parent/relative)


def bibliography_list(text,a,b,boundary):
    raw=text[a:b];lines=raw.splitlines(keepends=True);cursor=a;items=[]
    if boundary['kind']!=BIB_ROLE or boundary['source_span']!=span(text,a,b) or boundary['source_lead_original'] is not None or boundary['source_item_count'] not in (2,3) or len(lines)!=boundary['source_item_count']:
        raise ValueError('Retain an exact whole reviewed two/three-item source bibliography, not prose or a ranked rule list')
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Keep every original bibliography marker and complete citation line')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],
            'source_indentation_spaces_original':0,'source_marker_lexeme_original':'-','source_explicit_number_original':None,
            'source_parent_item_ordinal_from_indentation':None,'source_item_span':span(text,cursor,cursor+len(value)),
            'source_item_text_span':span(text,cursor+2,cursor+len(value)),'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b:raise ValueError('Preserve bibliography interval and original line endings')
    return {'source_list_role':BIB_ROLE,'source_span':span(text,a,b),'source_list_markup_original':raw,'source_lead_original':None,'source_lead_span':None,
        'source_items_original_in_order':items,'source_nesting_is_indentation_only_not_inferred_semantics':True}


def structured_hangeul_article(text,holds,boundaries):
    blocks=original_blocks(text);available=set(blocks);held=set();approved={};consumed=set();figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text))
    for h in holds:
        s=h['source_span'];key=s['unicode_start'],s['unicode_end'];marker=h['source_inline_quotation_marker_original']
        if key not in available or key in held or span(text,*key)!=s or h['scope']!=QUOTE_SCOPE or marker not in QUOTES or h['attribution_original']!=QUOTES[marker] or marker not in text[key[0]:key[1]]:
            raise ValueError('Keep the complete reviewed scholarly quotation paragraph and its exact attribution as a source-only gap')
        held.add(key)
    for a,b in blocks:
        if any(marker in text[a:b] for marker in QUOTES) and (a,b) not in held:
            raise ValueError('Do not leak a reviewed inline scholarly quotation into author prose')
    for boundary in boundaries:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in approved or key in held or span(text,*key)!=s:raise ValueError('One exact bibliography block requires one distinct source boundary')
        approved[key]=boundary
    prose=[];headings=[];lists=[]
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held:continue
        if any(a<f.end() and f.start()<b for f in figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remaining.strip():raise ValueError('Never discard prose adjoining a source figure')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if (a,b) in approved:lists.append(bibliography_list(text,a,b,approved[a,b]));consumed.add((a,b))
        elif heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unknown markup/list/quote/media cannot become author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if set(approved)!=consumed:raise ValueError('Consume every original bibliography exactly once')
    images=[original_figure(text,f) for f in figures]
    if any(r['source_caption_text_original'] is None or not r['image_path_original'].endswith('.svg') for r in images):raise ValueError('This reviewed subset has only SVG figures with original inside captions')
    return prose,headings,images,lists
