"""Reviewed inactive textproto comments and exact active-field ordinals; nothing is activated."""
import collections

from distill_uswds_type_spacing import span
from google_fonts_knowledge_source import literal_fields


def article_literal_fields(text,approved_comments):
    allowed={}
    for row in approved_comments:
        s=row['source_span'];key=(s['unicode_start'],s['unicode_end'])
        if key in allowed or span(text,*key)!=s or row['scope']!='original_commented_textproto_next_lesson_not_an_active_field_or_edge' or row['commented_source_field_activated'] is not False:
            raise ValueError('Keep one exact reviewed inactive metadata-comment identity and source span')
        if text[s['unicode_start']:s['unicode_end']]!=row['source_comment_markup_original'] or not row['source_comment_markup_original'].startswith('# next_lessons: '):
            raise ValueError('Original commented next-lesson text stays an inactive comment, never an edge')
        allowed[key]=row
    fields=[];comments=[];ordinals=collections.Counter();offset=0;used=set()
    for line in text.splitlines(keepends=True):
        raw=line.rstrip('\r\n');key=(offset,offset+len(raw))
        if raw.startswith('#'):
            if key not in allowed:raise ValueError('Unreviewed source metadata comment')
            comments.append(allowed[key]);used.add(key)
        else:
            for row in literal_fields(line,text,offset):
                name=row['source_field_original'];row['source_field_occurrence_ordinal']=ordinals[name];ordinals[name]+=1;fields.append(row)
        offset+=len(line)
    if used!=set(allowed):raise ValueError('Every reviewed inactive source comment must be consumed without activating its field')
    return fields,comments
