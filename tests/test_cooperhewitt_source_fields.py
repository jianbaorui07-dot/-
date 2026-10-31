import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from cooperhewitt_source_fields import image_locator, parsed, provenance, selected_metadata


class CooperHewittOriginalMetadataTests(unittest.TestCase):
    def test_display_and_raw_dimensions_remain_distinct_original_values(self):
        t = json.dumps({'id': '12', 'dimensions': '28.4 × 86.7 cm', 'dimensions_raw': {'height': ['27.90', 'centimeters'], 'width': ['86.40', 'centimeters']}})
        fields, _ = selected_metadata(t, parsed(t), 'objects')
        self.assertEqual(fields['dimensions_raw']['height'][0], '27.90')
        self.assertEqual(fields['dimensions'], '28.4 × 86.7 cm')

    def test_role_trailing_key_empty_label_and_string_counts_are_not_repaired(self):
        t = '{"id":"12","url ":"https://example.test/12","display_name":"","count_objects":"3327"}'
        fields, spans = selected_metadata(t, parsed(t), 'roles')
        self.assertIn('url ', fields); self.assertNotIn('url', fields)
        self.assertEqual(fields['display_name'], ''); self.assertEqual(fields['count_objects'], '3327')
        self.assertEqual(spans[1]['json_pointer'], '/url ')

    def test_decoded_unicode_and_raw_json_token_provenance_are_separate(self):
        t = '{"id":"12","description":"café \\u4e2d\\u6587\\nline"}'
        root = parsed(t); p = provenance(t, root.children['description'], ['description'])
        a, b = (p['source_value_span'][k] for k in ('unicode_start', 'unicode_end'))
        self.assertEqual(json.loads(t[a:b]), 'café 中文\nline')
        self.assertNotEqual(p['source_value_span']['utf8_byte_end'], b)

    def test_nullable_metadata_and_unknown_dynamic_json_are_not_coerced(self):
        t = '{"id":"12","period_id":null,"provenance":""}'
        fields, _ = selected_metadata(t, parsed(t), 'objects')
        self.assertIsNone(fields['period_id']); self.assertEqual(fields['provenance'], '')
        for raw in ('{"id":"12","x":invoke()}', '{"id":"12","id":"13"}', '{"id":"12"} trailing'):
            with self.assertRaises(ValueError):
                parsed(raw)

    def test_image_urls_are_inert_references_without_a_rights_or_pixels_promotion(self):
        r = {'url': 'https://example.test/image.jpg', 'width': 300, 'height': 300, 'is_primary': '1', 'image_id': '99'}
        t = json.dumps({'images': [{'sq': r}]}); n = parsed(t).children['images'].children[0].children['sq']
        out = image_locator(t, n, '12', 0, 'sq')
        self.assertEqual(out['source_locator_original']['is_primary'], '1')
        self.assertFalse(out['image_rights_granted_by_metadata_license'])
        self.assertFalse(out['image_pixels_or_equivalence_verified']); self.assertFalse(out['image_bytes_downloaded'])
