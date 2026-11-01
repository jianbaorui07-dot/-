"""Literal CJK source hierarchy and captions outside figures; no markup relocation or rendering."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/type_in_china_japan_and_korea/'
BOOK_SCOPE='original_external_book_attribution_post_figure_caption_provenance_only'
POST_STATUS={'original_post_figure_caption_kept_as_metadata_not_moved_inside_figure','external_book_attribution_provenance_only_native_scan_rights_unverified'}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or len(native)!=len(set(native)) or len(native)!=6 or native!=selected:raise ValueError('Require one exact absent CJK module and all six original unique lesson fields in native order')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|jpg)',relative):raise ValueError('Keep only exact inert original CJK SVG/JPG path metadata')
    return str(PurePosixPath(path).parent/relative)


def checked_post_caption(text,boundary,figures):
    fs=boundary['source_preceding_figure_span'];gs=boundary['source_gap_span'];cs=boundary['source_post_figure_caption_markup_span'];ts=boundary['source_caption_text_span']
    fa,fb,ga,gb,ca,cb,ta,tb=fs['unicode_start'],fs['unicode_end'],gs['unicode_start'],gs['unicode_end'],cs['unicode_start'],cs['unicode_end'],ts['unicode_start'],ts['unicode_end']
    if any(span(text,a,b)!=s for a,b,s in [(fa,fb,fs),(ga,gb,gs),(ca,cb,cs),(ta,tb,ts)]):raise ValueError('Keep exact original figure/gap/whole-caption/inner-text Unicode and UTF8 spans')
    prior=[f for f in figures if f.end()<ca]
    if not prior or (prior[-1].start(),prior[-1].end())!=(fa,fb) or ga!=fb or gb!=ca or text[ga:gb]!='\n' or boundary['source_gap_lexeme_original']!='\n':raise ValueError('A post-figure caption binds only the exact preceding figure and original single-newline gap')
    if text[ca:cb]!=boundary['source_caption_markup_original'] or text[ta:tb]!=boundary['source_caption_text_original'] or text[ca:ta]!='<figcaption>' or text[tb:cb]!='</figcaption>':raise ValueError('The original caption remains outside its figure; never move or repair the source markup')
    if boundary['source_caption_status'] not in POST_STATUS or boundary['source_caption_moved_into_original_figure_or_dom_rendered'] is not False:raise ValueError('Keep the reviewed source caption status without DOM rendering or relocation')
    external='Ahn Graphics 2014.' in text[ta:tb]
    if external!=(boundary['source_caption_status']=='external_book_attribution_provenance_only_native_scan_rights_unverified'):raise ValueError('Keep the explicit external book attribution and unverified native scan rights separate')
    return boundary


def structured_cjk_article(text,holds,post_boundaries):
    blocks=original_blocks(text);figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));caps=list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',text))
    if any(f.start()<=c.start()<c.end()<=f.end() for f in figures for c in caps):raise ValueError('This reviewed CJK subset has no captions inside its original figure markup')
    outside={(c.start(),c.end()) for c in caps};approved={}
    for boundary in post_boundaries:
        row=checked_post_caption(text,boundary,figures);s=row['source_post_figure_caption_markup_span'];key=s['unicode_start'],s['unicode_end']
        if key in approved:raise ValueError('Keep each literal post-figure caption exactly once')
        approved[key]=row
    if set(approved)!=outside:raise ValueError('Every original post-figure caption needs a reviewed exact source context')
    expected_book={key for key,r in approved.items() if r['source_caption_status']=='external_book_attribution_provenance_only_native_scan_rights_unverified'};held=set()
    for hold in holds:
        sp=hold['source_span'];key=sp['unicode_start'],sp['unicode_end']
        if key not in expected_book or key in held or span(text,*key)!=sp or hold['scope']!=BOOK_SCOPE or hold['attribution_original']!=approved[key]['source_caption_text_original']:raise ValueError('Only the complete explicit external book attribution caption is a provenance-only hold')
        held.add(key)
    if held!=expected_book:raise ValueError('External book attribution cannot become author prose or native scan permission')
    structural=[(f.start(),f.end()) for f in figures]+list(outside);prose=[];headings=[]
    for a,b in blocks:
        raw=text[a:b]
        if any(a<hi and lo<b for lo,hi in structural):
            uncovered=''.join(text[pos] for pos in range(a,b) if not any(lo<=pos<hi for lo,hi in structural))
            if uncovered.strip():raise ValueError('Never silently drop text adjoining a source figure or post-caption block')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed source lists/markup/captions cannot become complete author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    images=[original_figure(text,f) for f in figures]
    if any(r['source_caption_text_original'] is not None or r['source_caption_span'] is not None for r in images):raise ValueError('Preserve original inside-figure caption absence even where a post-caption follows')
    return prose,headings,images,[]
