"""Fixed original Latin type history, complete inline-quotation gaps and inert SVG boundaries."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks,original_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/history_of_type/'
NATIVE_IDS=['the_invention_of_type','what_have_the_romans_ever_done_for_us','transitional_faces','modern_type','display_type','from_metal_to_digital','fitting_the_line','justification_hyphenation','the_tight_not_touching_style']
QUOTE_SCOPE='complete_original_paragraph_with_inline_external_historical_quotation_provenance_only'
QUOTES={'three fingers write, but the whole body aches.':'medieval copyists or scribes','horrible mass of books which keeps on growing.':'Gottfried Leibniz','It is one of the most beautiful that Art has hitherto produced.':'Benjamin Franklin','As a literary man, I condemn his editions, as a typographer I admire them.':'Firmin Didot'}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or native!=NATIVE_IDS or selected!=native[:6]:
        raise ValueError('Keep the exact absent nine-native-field history module with six native-first bodies and three unmaterialized targets')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.svg',relative):
        raise ValueError('Only exact inert original history SVG metadata paths are reviewed')
    return str(PurePosixPath(path).parent/relative)


def structured_history_article(text,holds,boundaries):
    if boundaries:raise ValueError('No source list/table/additional boundary is reviewed for these six original history guides')
    blocks=original_blocks(text);available=set(blocks);held=set();figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text))
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end'];marker=hold['source_inline_quotation_marker_original']
        if key not in available or key in held or span(text,*key)!=s or hold['scope']!=QUOTE_SCOPE or marker not in QUOTES or hold['attribution_original']!=QUOTES[marker] or marker not in text[key[0]:key[1]] or QUOTES[marker] not in text[key[0]:key[1]]:
            raise ValueError('Keep the complete original quotation paragraph and literal in-paragraph attribution as one source-only gap')
        held.add(key)
    for a,b in blocks:
        if any(marker in text[a:b] for marker in QUOTES) and (a,b) not in held:
            raise ValueError('Do not leak inline external historical quotations into original author prose')
    prose=[];headings=[]
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held:continue
        if any(a<f.end() and f.start()<b for f in figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remaining.strip():raise ValueError('Never silently discard original prose adjoining an inert figure')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:
            raise ValueError('Unknown markup/list/quote/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    images=[original_figure(text,f) for f in figures]
    if any(not r['image_path_original'].endswith('.svg') for r in images):raise ValueError('Only original SVG figure references are reviewed, without native bytes or rendering')
    return prose,headings,images,[]
