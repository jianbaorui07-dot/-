"""Remaining native Syllabics guides: whole external endnotes, exact old prose/citation reuse and original glyph statements."""
import re
from distill_uswds_type_spacing import span
from distill_rico_annotation_metadata import sha
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_readability_source import source_figure
from google_fonts_knowledge_syllabics_intro_source import BASE,NATIVE_IDS,COMPOUND,asset_path
from google_fonts_knowledge_increment_refs import selected_new_lessons

ENDNOTE_SCOPE='complete_original_external_email_pdf_or_interview_endnote_paragraph_provenance_only'
PRIOR_SCOPE='original_adjacent_unnumbered_endnote_paragraph_context_only_not_a_merged_vote_or_identity'
WORKS_KIND='original_works_sourced_exact_text_reference_occurrence'


def select_remaining_module(fields,old_ids,selected,available):
    native=[f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons']
    if native!=NATIVE_IDS or selected!=native[1:] or native[0] not in old_ids:raise ValueError('Keep the exact existing five-native-field module, accepted first body and four remaining original IDs')
    return selected_new_lessons(native,old_ids,selected,available)


def structured_local_syllabics_article(text,holds,boundaries,works):
    blocks=original_blocks(text);available=set(blocks);figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));images=[source_figure(text,f) for f in figures]
    if any(row['source_caption_text_original'] is None for row in images):raise ValueError('Every original local Syllabics figure has an inside caption')
    held={};approved={};cited={}
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end'];label=hold['source_endnote_label_lexeme_original'];raw=text[key[0]:key[1]]
        if key not in available or key in held or span(text,*key)!=s or hold['scope']!=ENDNOTE_SCOPE or hold['external_contact_resource_download_or_actual_preference_vote_inferred'] is not False:raise ValueError('Keep each exact complete external email/PDF/interview endnote paragraph as provenance, not a vote or author-only fragment')
        if label is None:
            if not raw.startswith('Dennis Cumberland and Francois Prince;') or hold['source_prior_endnote_paragraph_context'] is None:raise ValueError('Preserve the original unnumbered paragraph and separate preceding endnote context without inventing a label')
        elif label not in ('\\[1\\]','\\[2\\]') or not raw.startswith(label) or hold['source_prior_endnote_paragraph_context'] is not None:raise ValueError('Keep only the original escaped source label and complete endnote block')
        held[key]=hold
    for hold in holds:
        prior=hold['source_prior_endnote_paragraph_context']
        if prior is None:continue
        s=prior['source_span'];key=s['unicode_start'],s['unicode_end'];end=hold['source_span']['unicode_start']
        if prior['scope']!=PRIOR_SCOPE or key not in held or not held[key]['source_endnote_label_lexeme_original'] or prior['source_path']!=hold['source_path'] or prior['source_file_sha256']!=hold['source_file_sha256'] or span(text,*key)!=s or s['unicode_end']>=end or span(text,s['unicode_end'],end)!=prior['source_gap_span'] or text[s['unicode_end']:end]!='\n\n' or prior['source_gap_lexeme_original']!='\n\n':raise ValueError('Retain the exact adjacent labelled endnote/full gap/unnumbered paragraph intervals without merging attribution or votes')
    for boundary in boundaries:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in approved or key in held or span(text,*key)!=s or boundary['kind']!=COMPOUND:raise ValueError('Only exact reviewed heading/single-newline/complete-prose source blocks are supported')
        approved[key]=boundary
    for entry in works:
        s=entry['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in cited or key in held or key in approved or span(text,*key)!=s or entry['kind']!=WORKS_KIND or sha(text[key[0]:key[1]].encode())!=entry['source_entry_exact_text_sha256'] or entry['source_entry_is_provenance_only_not_author_prose'] is not True:raise ValueError('Keep the whole original unbulleted citation paragraph as an exact old-text reference occurrence')
        cited[key]=entry
    prose=[];headings=[];consumed=set();cited_seen=set();held_seen=set();metadata_section=False
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held:held_seen.add((a,b));continue
        if (a,b) in cited:cited_seen.add((a,b));continue
        if any(a<f.end() and f.start()<b for f in figures):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remaining.strip():raise ValueError('Never discard original prose adjoining figures')
            continue
        if (a,b) in approved:
            boundary=approved[a,b];hs=boundary['source_heading_span'];gs=boundary['source_gap_span'];ps=boundary['source_author_paragraph_span'];ha,hb=hs['unicode_start'],hs['unicode_end'];pa,pb=ps['unicode_start'],ps['unicode_end'];heading=text[ha:hb]
            if ha!=a or pb!=b or span(text,ha,hb)!=hs or span(text,pa,pb)!=ps or span(text,hb,pa)!=gs or text[hb:pa]!='\n' or boundary['source_gap_lexeme_original']!='\n' or heading!=boundary['source_heading_markup_original'] or '\n' in text[pa:pb]:raise ValueError('Preserve original unblanked heading/body intervals and one newline without rewriting old source')
            match=re.fullmatch(r'(#{2,3}) ([^\r\n]+)',heading)
            if not match:raise ValueError('One literal source heading is required')
            headings.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':hs});prose.append({'source_span':ps,'decoded_source_text_original':text[pa:pb]});consumed.add((a,b));continue
        match=re.fullmatch(r'(#{2,3})[ \t]+([^\r\n]+)',raw)
        if match:
            headings.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':span(text,a,b)})
            if match[2].startswith('Endnotes') or match[2]=='Works sourced':metadata_section=True
        elif metadata_section or raw.lstrip(' \t').startswith(('<','>','|','[//]:','```','![','#','\\[1\\]','\\[2\\]')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unknown footer/list/quote/resource/markup cannot become original author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if consumed!=set(approved) or cited_seen!=set(cited) or held_seen!=set(held):raise ValueError('Consume each exact whole compound/citation/endnote source boundary once')
    return prose,headings,images,[]
