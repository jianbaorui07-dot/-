"""Preserve one qualified complete publisher promotion outside knowledge targets."""
from distill_uswds_type_spacing import span
from google_fonts_glossary_increment_source import (
    asset_path, caption_font_anchor, checked_wording_observation, term_metadata, whitespace_gaps,
)
from google_fonts_knowledge_source import article_structure

PROMOTION = 'By reading **Google Fonts Knowledge**, you’re on your way to becoming a skilled typographer.'
SCOPE = 'complete_original_publisher_promotional_paragraph_inert_reference_not_design_knowledge_target'


def checked_body_parts(text, holds):
    if len(holds) > 1:
        raise ValueError('Only the single qualified complete original promotional paragraph is held')
    positions = []
    for hold in holds:
        position = hold['source_span']
        start, end = position['unicode_start'], position['unicode_end']
        if (hold['source_path'] != 'cc-by-sa/knowledge/glossary/terms/typographer/content.md'
                or hold['scope'] != SCOPE
                or hold['original_source_markup'] != PROMOTION
                or hold['source_promotional_statement_executed_or_promoted_to_actual_skill_training_or_knowledge'] is not False):
            raise ValueError('Unreviewed original publisher promotion scope')
        if span(text, start, end) != position or text[start:end] != PROMOTION:
            raise ValueError('Changed exact complete original promotional paragraph')
        prose, _, _, _ = article_structure(text, [])
        matches = [row for row in prose if row['source_span'] == position and row['decoded_source_text_original'] == PROMOTION]
        if len(matches) != 1:
            raise ValueError('Promotion hold must cover the complete original paragraph')
        positions.append(position)
    return article_structure(text, positions)
