import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_uswds_type_spacing import span
from google_fonts_knowledge_inert_video import CAPTION_HOLD, video_attributes, video_figure


class InertSourceVideoAndWithheldCaptionBoundaries(unittest.TestCase):
    def fixture(self, caption):
        text = 'É\n\n<figure>\n\n<video autoplay muted src="images/web-fonts2.mp4" type="video/mp4"></video>\n\n' + caption + '\n\n</figure>'
        f = re.search(r'<figure>[\s\S]*?</figure>', text); tag = re.search(r'<video\b[^>]*></video>', text); a = text.index(caption); b = a + len(caption)
        boundary = {'source_span': span(text, f.start(), f.end()), 'source_video_tag_span': span(text, tag.start(), tag.end()),
            'source_video_path_original': 'images/web-fonts2.mp4', 'source_caption_block_span': span(text, a, b), 'source_caption_quoted_attribution_held': False}
        return text, f, boundary

    def test_boolean_html_attribute_presence_order_and_exact_value_spans_are_data(self):
        text, _, _ = self.fixture('*Original caption.*'); tag = re.search(r'<video\b[^>]*></video>', text); rows = video_attributes(text, tag)
        self.assertEqual([r['source_attribute_name_original'] for r in rows], ['autoplay', 'muted', 'src', 'type'])
        self.assertIsNone(rows[0]['decoded_value_original']); self.assertIsNone(rows[0]['source_value_span'])
        s = rows[2]['source_value_span']; self.assertEqual(text[s['unicode_start']:s['unicode_end']], '"images/web-fonts2.mp4"')
        self.assertEqual(text.encode()[s['utf8_byte_start']:s['utf8_byte_end']].decode(), '"images/web-fonts2.mp4"')

    def test_present_held_caption_does_not_become_empty_or_absent_or_training_text(self):
        text, figure, boundary = self.fixture('*“External words,” says Speaker.*'); boundary['source_caption_quoted_attribution_held'] = True
        held = [{'scope': CAPTION_HOLD, 'source_span': boundary['source_caption_block_span']}]
        row = video_figure(text, figure, boundary, held)
        self.assertTrue(row['source_caption_presence_original']); self.assertIsNone(row['source_caption_markup_original'])
        self.assertEqual(row['source_caption_status'], 'present_external_attribution_text_held')
        with self.assertRaises(ValueError): video_figure(text, figure, boundary, [])

    def test_unquoted_caption_keeps_literal_html_links_without_opening_or_rendering(self):
        text, figure, boundary = self.fixture('*Original <a href="https://example.org">link</a> caption.*')
        row = video_figure(text, figure, boundary, [])
        self.assertIn('<a href=', row['source_caption_markup_original']); self.assertFalse(row['source_html_or_caption_links_executed'])
        self.assertFalse(row['source_video_requested_played_or_transcribed'])

    def test_unreviewed_event_attribute_external_media_path_or_reordered_attributes_reject(self):
        text, _, _ = self.fixture('*Original caption.*')
        for bad in [text.replace('autoplay muted', 'onclick="run()" muted'), text.replace('images/web-fonts2.mp4', 'https://example.org/movie.mp4'), text.replace('autoplay muted', 'muted autoplay')]:
            with self.assertRaises(ValueError): video_attributes(bad, re.search(r'<video\b[^>]*></video>', bad))


if __name__ == '__main__': unittest.main()
