"""Closed glossary increment fields and complete inert CSS provenance holds."""
import re

from distill_uswds_type_spacing import span
from google_fonts_glossary_source import asset_path,caption_font_anchor,whitespace_gaps
from google_fonts_knowledge_source import article_structure,literal_fields


def term_metadata(text):
    fields=literal_fields(text)
    if any(field['source_field_original'] not in {'name','excerpt','related_lessons','alt_ids','related_content_urls'} for field in fields):
        raise ValueError('Unreviewed glossary increment metadata field')
    if any(sum(field['source_field_original']==name for field in fields)!=1 for name in ('name','excerpt')):
        raise ValueError('Require one original name and a separate publisher excerpt')
    return fields


def checked_body_parts(text,holds):
    positions=[]
    for hold in holds:
        position=hold['source_span'];start,end=position['unicode_start'],position['unicode_end'];original=text[start:end]
        if span(text,start,end)!=position or original!=hold['original_source_markup']:
            raise ValueError('Changed complete original glossary code fence')
        if hold['scope']!='complete_original_css_fence_inert_reference_not_author_prose_target' or hold['original_source_language_label']!='css' or hold['source_code_or_comments_executed_or_repaired'] is not False:
            raise ValueError('Unreviewed original glossary hold scope')
        if re.fullmatch(r'```css\n[\s\S]*?^```(?:\n|$)',original,re.M) is None:
            raise ValueError('Require the complete original CSS fence as inert data')
        positions.append(position)
    return article_structure(text,positions)


def checked_wording_observation(text,specification):
    if specification['source_text_repaired'] is not False or specification['suggested_text_replacement'] is not None or specification['svg_pixels_code_or_browser_behavior_independently_tested'] is not False:
        raise ValueError('Original source observation cannot rewrite text or certify behavior')
    for occurrence in specification['original_literal_occurrences']:
        position=occurrence['source_span'];start,end=position['unicode_start'],position['unicode_end']
        if span(text,start,end)!=position or text[start:end]!=occurrence['literal_original']:
            raise ValueError('Changed original literal wording/whitespace span')
    return specification
