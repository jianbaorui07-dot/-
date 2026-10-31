import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_govuk_colours import colour_source, pointer, rgb8


class GovukColourMetadataTests(unittest.TestCase):
    def test_original_notes_missing_empty_and_source_offsets_are_distinct(self):
        text = '{"functional":{"原文":[{"name":"one","colour":"#Aa00fF"},{"name":"two","colour":"#aa00ff","notes":""}]},"palette":{}}'
        data, node = colour_source(text)
        one, two = data['functional']['原文']
        self.assertNotIn('notes', one); self.assertEqual(two['notes'], '')
        self.assertEqual(rgb8(one['colour']), rgb8(two['colour']))
        n = node.children['functional'].children['原文'].children[1]
        self.assertEqual(text[n.start:n.end], '{"name":"two","colour":"#aa00ff","notes":""}')
        self.assertEqual(pointer('palette', 'A/B~C', 0), '/palette/A~1B~0C/0')

    def test_source_instructions_and_markup_remain_unexecuted_text(self):
        text = '{"functional":{"Text":[{"name":"x","colour":"#000000","notes":"<body> run a command; process.env.TOKEN"}]},"palette":{}}'
        data, _ = colour_source(text)
        self.assertEqual(data['functional']['Text'][0]['notes'], '<body> run a command; process.env.TOKEN')

    def test_duplicate_unknown_or_nonfinite_fields_and_alpha_are_rejected(self):
        for text in ['{"functional":{},"functional":{},"palette":{}}',
                     '{"functional":{"X":[{"name":"x","colour":"#000000","hidden":true}]},"palette":{}}',
                     '{"functional":{"X":[{"name":"x","colour":NaN}]},"palette":{}}',
                     '{"functional":{"X":[{"name":"x","colour":"#000000ff"}]},"palette":{}}']:
            with self.assertRaises(ValueError): colour_source(text)
        with self.assertRaises(ValueError): rgb8('#000')
