"""Original spacing-history whole quotation gaps, literal prior contexts and inert mixed-media geometry."""
import re
from pathlib import PurePosixPath
from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/history_of_type/'
NATIVE_IDS=['the_invention_of_type','what_have_the_romans_ever_done_for_us','transitional_faces','modern_type','display_type','from_metal_to_digital','fitting_the_line','justification_hyphenation','the_tight_not_touching_style']
QUOTE_SCOPE='complete_original_paragraph_with_inline_external_typographic_quotation_provenance_only'
PRIOR_SCOPE='literal_earlier_quotation_attribution_context_only_not_inferred_current_paragraph_attribution'


def select_remaining_module(fields,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if native!=NATIVE_IDS or selected!=native[6:] or not set(native[:6])<=set(old_ids):
        raise ValueError('Keep the exact old nine-field history module, six accepted bodies and three remaining native IDs')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|jpg|gif)',relative):
        raise ValueError('Only exact inert original SVG/JPG/GIF paths are reviewed')
    return str(PurePosixPath(path).parent/relative)


def mixed_figure(text,figure):
    raw=figure.group();start=figure.start();images=list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[A-Za-z0-9._-]+\.(?:svg|jpg|gif))\)',raw));caps=list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',raw))
    if len(images)!=1 or raw.count('![')!=1 or len(caps)>1 or raw.count('<figcaption>')!=len(caps):raise ValueError('Keep one literal mixed-media image and zero or one original inside caption')
    image=images[0];cap=caps[0] if caps else None
    return {'source_figure_span':span(text,figure.start(),figure.end()),'source_reference_syntax_original':'html_figure',
        'image_path_original':image[2],'image_path_source_span':span(text,start+image.start(2),start+image.end(2)),
        'source_alt_text_original':image[1],'source_alt_span':span(text,start+image.start(1),start+image.end(1)),
        'source_caption_text_original':cap[1] if cap else None,'source_caption_span':span(text,start+cap.start(1),start+cap.end(1)) if cap else None}


def structured_spacing_history_article(text,holds,boundaries):
    if boundaries:raise ValueError('No extra list/table boundaries are reviewed for these three spacing-history guides')
    blocks=original_blocks(text);available=set(blocks);held=set();by_interval={};figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text))
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end'];marker=hold['source_quotation_evidence_marker_original'];names=hold['source_attribution_lexemes_present_in_paragraph_original'];prior=hold['source_prior_quotation_attribution_context'];raw=text[key[0]:key[1]]
        if key not in available or key in held or span(text,*key)!=s or hold['scope']!=QUOTE_SCOPE or not marker or marker not in raw or not isinstance(names,list) or any(not name or name not in raw for name in names) or hold['external_work_downloaded_or_independent_attribution_inferred'] is not False:
            raise ValueError('Preserve the entire exact externally quoted paragraph, marker and literal attribution list')
        if not names and prior is None:raise ValueError('Never invent attribution for an original paragraph without a name or reviewed earlier source context')
        held.add(key);by_interval[key]=hold
    for hold in holds:
        prior=hold['source_prior_quotation_attribution_context']
        if prior is None:continue
        s=prior['source_span'];key=s['unicode_start'],s['unicode_end']
        if prior['scope']!=PRIOR_SCOPE or prior['source_path']!=hold['source_path'] or prior['source_file_sha256']!=hold['source_file_sha256'] or key not in held or key[1]>=hold['source_span']['unicode_start'] or span(text,*key)!=s or not by_interval[key]['source_attribution_lexemes_present_in_paragraph_original']:
            raise ValueError('An absent in-paragraph attribution retains an exact earlier fully held source context, not an invented speaker')
    for a,b in blocks:
        if any(h['source_quotation_evidence_marker_original'] in text[a:b] for h in holds) and (a,b) not in held:
            raise ValueError('A reviewed external quote marker cannot leak into original author prose')
    prose=[];headings=[]
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held:continue
        if any(a<f.end() and f.start()<b for f in figures):
            remainder=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remainder.strip():raise ValueError('Never discard original prose adjoining an inert figure')
            continue
        heading=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if heading:headings.append({'level':len(heading[1]),'title_markup_original':heading[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:
            raise ValueError('Unknown markup/list/quote/media cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    return prose,headings,[mixed_figure(text,f) for f in figures],[]
