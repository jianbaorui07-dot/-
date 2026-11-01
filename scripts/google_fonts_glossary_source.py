"""Closed literal glossary metadata, source paths and inert caption references."""
from pathlib import PurePosixPath
import re

from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields


def term_metadata(text):
    fields=literal_fields(text)
    if any(field['source_field_original'] not in {'name','excerpt','related_lessons'} for field in fields):
        raise ValueError('Unreviewed glossary metadata field')
    if any(sum(field['source_field_original']==name for field in fields)!=1 for name in ('name','excerpt')):
        raise ValueError('Require one original term name and one separate publisher excerpt')
    return fields


def asset_path(body_path,relative):
    if not re.fullmatch(r'cc-by-sa/knowledge/glossary/terms/[a-z0-9_]+/content\.md',body_path) or not re.fullmatch(r'images/[a-zA-Z0-9._-]+\.svg',relative):
        raise ValueError('Unreviewed inert glossary-relative SVG locator')
    return str(PurePosixPath(body_path).parent/relative)


def caption_font_anchor(caption):
    if caption is None or not caption.startswith('Typeface: '):return None
    match=re.fullmatch(r'Typeface: <a href="(https://fonts\.google\.com/specimen/[a-zA-Z0-9+._-]+)">([^<>\r\n]+)</a>',caption)
    if match is None:raise ValueError('Unreviewed literal typeface caption shape')
    return {'name_original':match[2],'url_original':match[1],'name_start':match.start(2),'name_end':match.end(2),'url_start':match.start(1),'url_end':match.end(1)}


def whitespace_gaps(text,source_spans):
    gaps=[];cursor=0
    for position in sorted(source_spans,key=lambda position:position['unicode_start']):
        start,end=position['unicode_start'],position['unicode_end']
        if start<cursor or span(text,start,end)!=position:raise ValueError('Overlapping or changed complete glossary source block')
        if text[cursor:start].strip():raise ValueError('Unaccounted non-whitespace glossary source content')
        if start>cursor:gaps.append({'source_gap_lexeme_original':text[cursor:start],'source_gap_span':span(text,cursor,start)})
        cursor=end
    if text[cursor:].strip():raise ValueError('Unaccounted final glossary source content')
    if cursor<len(text):gaps.append({'source_gap_lexeme_original':text[cursor:],'source_gap_span':span(text,cursor,len(text))})
    return gaps
