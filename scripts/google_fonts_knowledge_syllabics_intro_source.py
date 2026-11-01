"""Original Syllabics introduction boundaries; no Unicode normalization, native rendering or ontology repair."""
import re
from pathlib import PurePosixPath
from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_readability_source import source_figure
from google_fonts_knowledge_increment_refs import selected_new_lessons

BASE='cc-by-sa/knowledge/modules/the_canadian_syllabics/'
NATIVE_IDS=['an_introduction_to_syllabics_typography','algonquian_syllabics','inuktut_syllabics','dene_syllabics','dakelh_carrier_syllabics']
COMPOUND='original_unblanked_heading_and_complete_following_author_paragraph'
MAP_LIST='original_map_grouping_literal_list'
CAPTION_SCOPE='complete_inside_figure_external_letter_or_2021_text_attribution_caption_provenance_only'
BLOCK_SCOPES={'complete_original_endnote_with_external_email_quotation_provenance_only','complete_original_source_acknowledgements_provenance_only_not_independent_people_or_votes'}


def select_new_module(path,fields,old_paths,old_ids,selected,available):
    native=[f['decoded_value_original'] for f in fields if f['source_field_original']=='lessons']
    if path!=BASE+'module.textproto' or path in set(old_paths) or native!=NATIVE_IDS or selected!=native[:1]:raise ValueError('Keep one absent five-field Syllabics module, one first native body and four unmaterialized targets')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:svg|png)',relative):raise ValueError('Only exact inert original Syllabics SVG/PNG paths are reviewed')
    return str(PurePosixPath(path).parent/relative)


def source_grouping(text,a,b,boundary):
    raw=text[a:b];label=boundary['source_group_label_original'];ls=boundary['source_group_label_span'];la,lb=ls['unicode_start'],ls['unicode_end'];same=boundary['source_lead_in_same_block'];lines=raw.splitlines(keepends=True);cursor=a
    if boundary['source_span']!=span(text,a,b) or boundary['kind']!=MAP_LIST or raw!=boundary['source_list_markup_original'] or span(text,la,lb)!=ls or text[la:lb]!=label or boundary['source_grouping_is_original_layout_only_not_verified_ontology'] is not True:raise ValueError('Preserve exact original map grouping/list/label intervals, not an inferred language taxonomy')
    if same:
        if la!=a or lines[0].rstrip('\r\n')!=label:raise ValueError('Only the exact original same-block first line is a grouping lead')
        cursor+=len(lines[0]);lines=lines[1:]
    elif lb>=a:raise ValueError('A separate original grouping lead must precede its own item-list block')
    first_item=cursor;gap=text[lb:first_item]
    if gap!=('\n' if same else '\n\n'):raise ValueError('Keep original single/double newline between the grouping label and items')
    items=[]
    for ordinal,line in enumerate(lines):
        value=line.rstrip('\r\n')
        if not value.startswith('- ') or not value[2:].strip():raise ValueError('Keep every complete original dash item line and trailing Unicode spaces')
        items.append({'source_item_ordinal':ordinal,'source_item_markup_original':value,'source_item_text_original':value[2:],'source_marker_lexeme_original':'-',
            'source_item_span':span(text,cursor,cursor+len(value)),'source_item_text_span':span(text,cursor+2,cursor+len(value)),
            'source_following_line_ending_original':line[len(value):]});cursor+=len(line)
    if cursor!=b or len(items)!=boundary['source_item_count'] or [r['source_item_markup_original'] for r in items]!=boundary['source_item_line_lexemes_original']:raise ValueError('Keep all source item lines and original order/line endings without normalization or regrouping')
    return {'source_span':span(text,a,b),'source_list_markup_original':raw,'source_list_role':MAP_LIST,'source_tradition_heading_span':boundary['source_tradition_heading_span'],
        'source_group_label_span':ls,'source_group_label_original':label,'source_lead_in_same_block':same,
        'source_lead_to_items_gap_span':span(text,lb,first_item),'source_lead_to_items_gap_lexeme_original':gap,
        'source_items_original_in_order':items,'source_grouping_is_original_layout_only_not_verified_ontology':True,
        'source_names_or_characters_normalized_merged_reparented_or_transliterated':False}


def structured_syllabics_article(text,holds,boundaries,bibliography):
    blocks=original_blocks(text);available=set(blocks);figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));images=[source_figure(text,f) for f in figures]
    if any(r['source_caption_text_original'] is None for r in images):raise ValueError('All original introduction figures retain a complete inside caption')
    held=set();caption_holds=[]
    for hold in holds:
        s=hold['source_span'];key=s['unicode_start'],s['unicode_end'];raw=text[key[0]:key[1]]
        if span(text,*key)!=s:raise ValueError('Keep every exact complete original source hold span')
        if hold['scope'] in BLOCK_SCOPES:
            if key not in available or key in held or hold['source_instructions_executed'] is not False:raise ValueError('Keep the exact complete endnote/acknowledgement paragraph as source metadata')
            if hold['scope'].startswith('complete_original_endnote'):
                if not raw.startswith('\\[1\\] Bill Jancewicz') or 'email correspondence with the author' not in raw:raise ValueError('Retain the complete original external email-quotation endnote, not a dequoted fragment')
            elif not raw.startswith('The author owes much gratitude'):raise ValueError('Keep the complete original acknowledgement block without invented contributor/voter identities')
            held.add(key)
        elif hold['scope']==CAPTION_SCOPE:
            matches=[r for r in images if r['source_caption_span']==s and r['source_figure_span']==hold['source_figure_span'] and r['source_caption_text_original']==hold['source_caption_text_original']]
            if len(matches)!=1 or hold['attribution_original'] not in raw or hold['native_letter_text_or_image_rights_inferred'] is not False:raise ValueError('Keep an exact complete original external letter/2021-text caption as provenance without relocating markup')
            caption_holds.append(hold)
        else:raise ValueError('Unreviewed source provenance hold scope')
    approved={};labels=set();works={}
    for boundary in boundaries:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in approved or key in held or span(text,*key)!=s or boundary['kind'] not in (COMPOUND,MAP_LIST):raise ValueError('One exact original compound/list block needs one reviewed distinct interval')
        approved[key]=boundary
        if boundary['kind']==MAP_LIST and not boundary['source_lead_in_same_block']:
            ls=boundary['source_group_label_span'];label=ls['unicode_start'],ls['unicode_end']
            if label not in available or label in labels:raise ValueError('Keep each separate original group label exactly once')
            labels.add(label)
    for boundary in bibliography:
        s=boundary['source_span'];key=s['unicode_start'],s['unicode_end']
        if key not in available or key in works or key in held or key in approved or span(text,*key)!=s or boundary['kind']!='complete_original_works_sourced_paragraph_provenance_only' or text[key[0]:key[1]]!=boundary['source_entry_text_original'] or boundary['native_cited_work_rights_or_independent_work_identity_inferred'] is not False:raise ValueError('Keep every unbulleted bibliography paragraph as an ordered whole provenance entry')
        works[key]=boundary
    prose=[];headings=[];lists=[];consumed=set();works_used=set()
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in held or (a,b) in labels:continue
        if (a,b) in works:works_used.add((a,b));continue
        if any(a<f.end() and f.start()<b for f in figures):
            remainder=''.join(text[pos] for pos in range(a,b) if not any(f.start()<=pos<f.end() for f in figures))
            if remainder.strip():raise ValueError('Never discard prose adjoining original figures')
            continue
        if (a,b) in approved:
            boundary=approved[a,b];consumed.add((a,b))
            if boundary['kind']==MAP_LIST:lists.append(source_grouping(text,a,b,boundary));continue
            hs=boundary['source_heading_span'];gs=boundary['source_gap_span'];ps=boundary['source_author_paragraph_span'];ha,hb=hs['unicode_start'],hs['unicode_end'];pa,pb=ps['unicode_start'],ps['unicode_end'];heading=text[ha:hb]
            if ha!=a or pb!=b or span(text,ha,hb)!=hs or span(text,pa,pb)!=ps or span(text,hb,pa)!=gs or text[hb:pa]!='\n' or boundary['source_gap_lexeme_original']!='\n' or heading!=boundary['source_heading_markup_original'] or '\n' in text[pa:pb]:raise ValueError('Keep exact original heading/single-newline/complete author paragraph without dropping or duplicating text')
            match=re.fullmatch(r'(#{1,6}) ([^\r\n]+)',heading)
            if not match or not text[pa:pb].strip():raise ValueError('Reviewed compound block requires a literal heading and complete following prose')
            headings.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':hs});prose.append({'source_span':ps,'decoded_source_text_original':text[pa:pb]});continue
        match=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if match:headings.append({'level':len(match[1]),'title_markup_original':match[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#','\\[1\\]','The author owes much gratitude')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unknown source grammar/quote/grouping/resource cannot become author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if consumed!=set(approved) or works_used!=set(works):raise ValueError('Consume every original compound/list/bibliography interval once')
    return prose,headings,images,lists
