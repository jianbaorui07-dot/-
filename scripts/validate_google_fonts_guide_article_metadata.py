"""Independently retain the one previously qualified inactive textproto comment and active fields."""
import collections

from validate_google_fonts_knowledge import fields, ref
from validate_uswds_font_metadata import digest, sha, span


def checked_article_metadata(text, article, article_ref, original_plan, original_groups):
    assert sha(text.encode()) == article['source_file_sha256']
    path = article['source_path']
    active = []
    comments = []
    ordinals = collections.Counter()
    offset = 0
    for line in text.splitlines(keepends=True):
        raw = line.rstrip('\r\n')
        if raw.startswith('#'):
            assert raw == '# next_lessons: "to_do_styling_type_on_the_web"', 'Unreviewed inactive metadata comment'
            comments.append({'source_path': path, 'source_file_sha256': article['source_file_sha256'],
                             'source_span': span(text, offset, offset + len(raw)),
                             'source_comment_markup_original': raw,
                             'scope': 'original_commented_textproto_next_lesson_not_an_active_field_or_edge',
                             'commented_source_field_activated': False})
        else:
            for row in fields(line, text, offset):
                name = row['source_field_original']
                row['source_field_occurrence_ordinal'] = ordinals[name]
                ordinals[name] += 1
                active.append(row)
        offset += len(line)
    assert active == article['source_fields_original_in_order']
    approved = [row for row in original_plan.get('source_metadata_comment_boundaries', []) if row['source_path'] == path]
    assert comments == approved, 'Do not accept an unqualified comment or alter its source position'
    expected = []
    for original in comments:
        expected.append({'sample_id': 'gf-knowledge-inactive-metadata-comment-' + digest([article_ref, original])[:24],
                         'source_repo': article['source_repo'], 'source_revision': article['source_revision'],
                         'source_path': path, 'source_file_sha256': article['source_file_sha256'],
                         'source_git_blob_sha': article['source_git_blob_sha'],
                         'source_article_ref': article_ref, **original,
                         'source_comment_instructions_executed': False,
                         'commented_target_promoted_to_navigation_or_next_work': False})
    delivered = [row for row in original_groups.get('source-metadata-comment-contexts.jsonl', []) if row['source_article_ref'] == article_ref]
    assert delivered == expected, 'The original inactive context stays inactive and unchanged'
    return active, [ref(article_ref['source_manifest'], 'source-metadata-comment-contexts.jsonl', row) for row in delivered]
