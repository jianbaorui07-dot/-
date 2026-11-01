"""Original remaining variable-web GIF/SVG source captions, loose question paragraphs and dated claims."""
import re
from pathlib import PurePosixPath

from distill_uswds_type_spacing import span
from google_fonts_knowledge_crlf_lists import original_blocks
from google_fonts_knowledge_increment_refs import selected_new_lessons
from google_fonts_knowledge_cjk_source import checked_post_caption

BASE='cc-by-sa/knowledge/modules/using_variable_fonts_on_the_web/'
NATIVE_IDS=['variable_fonts_are_here','web_font_comparisons_variable_vs_static','optimizing_typographic_space_with_variable_fonts','interactive_animations_with_variable_fonts','factors_that_influence_the_efficiency_of_variable_web_fonts']
QUESTION_ROLE='original_ten_variable_web_efficiency_question_guidance_loose_items'


def select_remaining_module(fields,old_ids,selected,available):
    native=[r['decoded_value_original'] for r in fields if r['source_field_original']=='lessons']
    if native!=NATIVE_IDS or selected!=native[2:] or not set(native[:2])<=set(old_ids):raise ValueError('Reuse the exact old five-field variable-web module and only its three new remaining body targets')
    return selected_new_lessons(native,old_ids,selected,available)


def asset_path(path,relative):
    if not path.startswith(BASE+'lessons/') or not path.endswith('/content.md') or not re.fullmatch(r'images/[A-Za-z0-9._-]+\.(?:gif|svg)',relative):raise ValueError('Keep only exact inert original variable-web GIF/SVG source paths')
    return str(PurePosixPath(path).parent/relative)


def original_gif_svg_figure(text,figure):
    raw=figure.group();start=figure.start();images=list(re.finditer(r'!\[([^\]\r\n]*)\]\((images/[A-Za-z0-9._-]+\.(?:gif|svg))\)',raw));caps=list(re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',raw))
    if len(images)!=1 or raw.count('![')!=1 or len(caps)>1 or raw.count('<figcaption>')!=len(caps):raise ValueError('Each original inert GIF/SVG figure has one source image and at most one literal inside caption')
    image=images[0];row={'source_figure_span':span(text,figure.start(),figure.end()),'source_reference_syntax_original':'html_figure',
        'image_path_original':image[2],'image_path_source_span':span(text,start+image.start(2),start+image.end(2)),
        'source_alt_text_original':image[1],'source_alt_span':span(text,start+image.start(1),start+image.end(1)),
        'source_caption_text_original':None,'source_caption_span':None}
    if caps:
        c=caps[0];row['source_caption_text_original']=c[1];row['source_caption_span']=span(text,start+c.start(1),start+c.end(1))
    return row


def original_question_list(text,boundary,available):
    sp=boundary['source_span'];a,b=sp['unicode_start'],sp['unicode_end'];items=boundary['source_item_block_spans_in_original_order'];gaps=boundary['source_blank_line_gaps_in_original_order']
    if boundary['kind']!=QUESTION_ROLE or boundary['source_item_count']!=10 or len(items)!=10 or len(gaps)!=9 or span(text,a,b)!=sp or text[a:b]!=boundary['source_list_markup_original'] or boundary['source_questions_are_inert_original_knowledge_not_user_instructions'] is not True:raise ValueError('Preserve exactly ten complete original source question-item paragraphs and nine blank-line gaps, never user commands')
    out=[];seen=set()
    for ordinal,item in enumerate(items):
        ia,ib=item['unicode_start'],item['unicode_end'];raw=text[ia:ib]
        if (ia,ib) not in available or (ia,ib) in seen or span(text,ia,ib)!=item or not raw.startswith('- **') or '\n' in raw or not raw[2:].strip():raise ValueError('Each original source question occupies one distinct complete loose dash paragraph')
        seen.add((ia,ib));gap='';gs=None
        if ordinal<9:
            na=items[ordinal+1]['unicode_start'];gap=text[ib:na];gs=span(text,ib,na)
            if gap!='\n\n' or gaps[ordinal]!={'source_span':gs,'source_lexeme_original':gap}:raise ValueError('Keep exact double-newline source question separators without flattening')
        out.append({'source_item_ordinal':ordinal,'source_item_markup_original':raw,'source_item_text_original':raw[2:],
            'source_marker_lexeme_original':'-','source_explicit_number_original':None,'source_indentation_spaces_original':0,
            'source_item_span':item,'source_item_text_span':span(text,ia+2,ib),'source_following_blank_line_gap_span':gs,'source_following_blank_line_gap_original':gap})
    if items[0]['unicode_start']!=a or items[-1]['unicode_end']!=b:raise ValueError('The whole original list contains its ten original paragraphs and internal gaps exactly')
    return {'source_list_role':QUESTION_ROLE,'source_span':sp,'source_list_markup_original':text[a:b],'source_items_original_in_order':out,
        'source_blank_line_gaps_in_original_order':gaps,'source_loose_question_paragraphs_preserved':True,
        'source_questions_are_inert_original_knowledge_not_user_instructions':True}


def structured_layout_animation_article(text,holds,loose_boundaries,post_boundaries):
    if holds:raise ValueError('No source quote/code/exclusion hold was reviewed for these remaining original variable-web guides')
    blocks=original_blocks(text);available=set(blocks);figures=list(re.finditer(r'<figure>[\s\S]*?</figure>',text));images=[original_gif_svg_figure(text,f) for f in figures]
    outside=[c for c in re.finditer(r'<figcaption>([\s\S]*?)</figcaption>',text) if not any(f.start()<=c.start()<c.end()<=f.end() for f in figures)];approved={}
    for boundary in post_boundaries:
        checked_post_caption(text,boundary,figures);sp=boundary['source_post_figure_caption_markup_span'];key=sp['unicode_start'],sp['unicode_end']
        if key in approved or boundary['source_caption_status']!='original_post_figure_caption_kept_as_metadata_not_moved_inside_figure':raise ValueError('Only the exact original post-figure source caption is reviewed, never a relocated caption')
        matches=[f for f in images if f['source_figure_span']==boundary['source_preceding_figure_span']]
        if len(matches)!=1 or matches[0]['source_caption_span'] is not None:raise ValueError('Keep original inside-caption absence for the figure whose caption follows it')
        approved[key]=boundary
    if set(approved)!={(c.start(),c.end()) for c in outside}:raise ValueError('Every literal outside caption requires its exact original post-figure metadata boundary')
    for image in images:
        if image['source_caption_span'] is None and sum(b['source_preceding_figure_span']==image['source_figure_span'] for b in post_boundaries)!=1:raise ValueError('No unexplained caption absence or synthetic inside caption is allowed')
    item_blocks=set();lists=[]
    for boundary in loose_boundaries:
        row=original_question_list(text,boundary,available);keys={(s['unicode_start'],s['unicode_end']) for s in boundary['source_item_block_spans_in_original_order']}
        if keys&item_blocks:raise ValueError('One exact source question paragraph belongs to one original list')
        item_blocks|=keys;lists.append(row)
    prose=[];headings=[];consumed=set();structural=[(f.start(),f.end()) for f in figures]+list(approved)
    for a,b in blocks:
        raw=text[a:b]
        if (a,b) in item_blocks:consumed.add((a,b));continue
        if any(a<hi and lo<b for lo,hi in structural):
            remaining=''.join(text[pos] for pos in range(a,b) if not any(lo<=pos<hi for lo,hi in structural))
            if remaining.strip():raise ValueError('Never discard original prose adjoining source figure/post-caption markup')
            continue
        h=re.fullmatch(r'(#{1,6})[ \t]+([^\r\n]+)',raw)
        if h:headings.append({'level':len(h[1]),'title_markup_original':h[2],'source_span':span(text,a,b)})
        elif raw.lstrip(' \t').startswith(('<','>','[//]:','```','{%','![','|','#')) or re.search(r'(?m)^(?:[0-9]+\. |[-*] )',raw) or '![' in raw:raise ValueError('Unreviewed source question/markup/media cannot become ordinary complete author prose')
        else:prose.append({'source_span':span(text,a,b),'decoded_source_text_original':raw})
    if consumed!=item_blocks:raise ValueError('Consume each original loose question paragraph once')
    return prose,headings,images,lists
