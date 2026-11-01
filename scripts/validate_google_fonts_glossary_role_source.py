"""Independent complete-paragraph exclusion using token/line source reconstruction."""
from validate_google_fonts_glossary_increment_source import (
    body_parts as all_body_parts, gaps, glossary_asset_path, metadata_fields,
)
from validate_uswds_font_metadata import span


def body_parts(text, holds):
    prose, figures = all_body_parts(text, [])
    assert len(holds) <= 1
    for hold in holds:
        position = hold['source_span']
        a, b = position['unicode_start'], position['unicode_end']
        assert hold['source_path'] == 'cc-by-sa/knowledge/glossary/terms/typographer/content.md'
        assert hold['scope'] == 'complete_original_publisher_promotional_paragraph_inert_reference_not_design_knowledge_target'
        assert hold['source_promotional_statement_executed_or_promoted_to_actual_skill_training_or_knowledge'] is False
        assert text[a:b] == hold['original_source_markup'] == 'By reading **Google Fonts Knowledge**, you’re on your way to becoming a skilled typographer.'
        assert span(text, a, b) == position
        matching = [(original, source_span) for original, source_span in prose if source_span == position and original == text[a:b]]
        assert len(matching) == 1
        prose = [row for row in prose if row != matching[0]]
    return prose, figures
