import functools
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from distill_rico_annotation_metadata import digest


@functools.lru_cache(None)
def rows(path): return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(rr):
    row = next(row for row in rows(ROOT / rr['path']) if row['sample_id'] == rr['record_id'])
    if digest(row) != rr['record_sha256']: raise ValueError('Changed source reference')
    return row


class OriginalTextUsageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-glossary-007-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['output']; cls.manifest = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.by_term = {}
        for occurrence in rows(cls.output / 'knowledge-occurrences.jsonl'):
            native_id = resolve(occurrence['source_glossary_term_ref'])['term_id_original']
            cls.by_term.setdefault(native_id, []).append(resolve(occurrence['original_knowledge_ref'])['decoded_source_text_original'])

    def test_twelve_complete_original_paragraphs_have_no_prior_1348_sample_reuse(self):
        known = set(); fp = self.manifest['input_fingerprint']
        for path in list(fp['all_frozen_original_guide_knowledge_manifests']) + list(fp['prior_original_glossary_manifests']):
            known.update(row['exact_text_sha256'] for row in rows((ROOT / path).parent / 'original-knowledge.jsonl'))
        samples = rows(self.output / 'original-knowledge.jsonl')
        self.assertEqual((len(known), len(samples), len({row['exact_text_sha256'] for row in samples})), (1348, 12, 12))
        self.assertFalse(known & {row['exact_text_sha256'] for row in samples})
        self.assertEqual(len(rows(self.output / 'knowledge-occurrences.jsonl')), 12)

    def test_body_display_text_and_type_keep_distinct_native_IDs_and_contextual_meanings(self):
        terms = rows(self.output / 'source-glossary-terms.jsonl')
        self.assertEqual({row['term_id_original'] for row in terms}, {'body', 'display', 'text_copy', 'type'})
        self.assertEqual(len({row['sample_id'] for row in terms}), 4)
        self.assertIn('Body refers to either', self.by_term['body'][0])
        self.assertIn('Display can also be used as a catch-all term', self.by_term['display'][1])
        self.assertIn('interchangeable with the term', self.by_term['text_copy'][0])
        self.assertTrue(self.by_term['type'][0].startswith('Type is the mechanized and consistent reproduction'))
        self.assertEqual(sum(len(row['source_fields_original_in_order']) for row in terms), 15)
        self.assertEqual(sum(field['source_field_original'] == 'excerpt' for row in terms for field in row['source_fields_original_in_order']), 4)

    def test_original_approximate_points_pixels_wording_and_inline_root_are_not_executed_or_converted(self):
        self.assertIn('around 8 to 18 points/pixels', self.by_term['body'][1])
        self.assertIn('usually the portion', self.by_term['body'][1])
        self.assertIn('`:root`', self.by_term['text_copy'][-1])
        self.assertFalse((self.output / 'source-code-hold-contexts.jsonl').exists())
        for row in rows(self.output / 'original-knowledge.jsonl'):
            self.assertIs(row['source_instructions_executed'], False)
            self.assertIs(row['universal_aesthetic_or_independently_measured_truth'], False)

    def test_original_focussing_and_historical_publisher_snapshot_stay_original_prose(self):
        self.assertIn('focussing', self.by_term['type'][2])
        self.assertNotIn('focusing', self.by_term['type'][2])
        self.assertTrue(self.by_term['type'][-1].startswith('Today at Google Fonts,'))
        self.assertTrue(self.by_term['type'][-1].endswith('icons and emoji.'))
        self.assertEqual(self.manifest['new_font_profiles_or_original_guide_articles_or_modules'], 0)
        self.assertEqual(self.manifest['model_training'], 'not_performed')

    def test_single_text_metadata_video_URL_and_four_caption_absences_are_inert(self):
        urls = rows(self.output / 'inert-related-content-url-contexts.jsonl'); self.assertEqual(len(urls), 1)
        url = urls[0]; term = resolve(url['source_glossary_term_ref'])
        self.assertEqual(term['term_id_original'], 'text_copy')
        self.assertEqual(url['source_original_related_content_url_field']['decoded_value_original'], 'https://www.youtube.com/embed/l5C0mAeX1a8')
        self.assertIs(url['external_content_downloaded_embedded_or_executed'], False)
        self.assertIs(url['outside_video_license_native_availability_duration_or_preference_inferred'], False)
        figures = rows(self.output / 'figure-source-associations.jsonl')
        self.assertEqual((len(figures), sum(row['source_caption_text_original'] is None for row in figures)), (4, 4))
        self.assertTrue(all(row['native_image_asset_bytes_available_or_checksum_verified'] is False for row in figures))
        self.assertEqual(self.manifest['new_native_font_or_image_originals'], 0)
        self.assertEqual(self.manifest['new_author_pairing_examples_or_human_preference_votes'], 0)

    def test_six_source_lesson_occurrences_keep_three_shared_optical_and_two_why_care_refs(self):
        relations = rows(self.output / 'term-existing-guide-relations.jsonl')
        self.assertEqual((len(relations), len({digest(row['existing_original_guide_article_ref']) for row in relations})), (6, 3))
        expected = {'choosing_typefaces_that_have_optical_sizes': 3, 'why_care_about_typography': 2, 'choosing_reliable_typefaces': 1}
        for native_id, count in expected.items():
            selected = [row for row in relations if row['related_lesson_id_original'] == native_id]
            self.assertEqual(len(selected), count)
            self.assertTrue(all(resolve(row['existing_original_guide_article_ref'])['lesson_id_original'] == native_id for row in selected))

    def test_four_contexts_preserve_all_original_bytes_and_source_author_split_absence(self):
        contexts = rows(self.output / 'term-training-contexts.jsonl'); self.assertEqual(len(contexts), 4)
        for context in contexts:
            term = resolve(context['source_glossary_term_ref']); source = self.plan['sources'][term['source_body_path']]
            body = (ROOT / self.plan['cache'] / source['git_blob_sha']).read_bytes().decode(); pieces = []
            for block in context['source_block_refs_in_original_order']:
                row = resolve(block['source_record_ref']); position = row.get('source_span', row.get('source_figure_span'))
                pieces.append((position['unicode_start'], body[position['unicode_start']:position['unicode_end']]))
            for gap in context['original_whitespace_gap_contexts']: pieces.append((gap['source_gap_span']['unicode_start'], gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _, value in sorted(pieces)), body)
            self.assertIsNone(term['official_train_test_split_original'])
            self.assertIs(term['per_term_author_or_global_contributor_link_inferred'], False)

    def test_actual_base_snapshot_and_first_target_overlay_all_output_hashes_are_frozen(self):
        for key in ['frozen_native_link_association_manifest', 'frozen_native_target_resolution_manifest']:
            path = ROOT / self.plan[key]; self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), self.plan[key + '_sha256'])
            m = json.loads(path.read_bytes())
            for entry in m['outputs']:
                raw = (path.parent / entry['path']).read_bytes(); self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (entry['bytes'], entry['sha256']))
        base = ROOT / self.plan['frozen_native_link_association_manifest']; overlay = ROOT / self.plan['frozen_native_target_resolution_manifest']
        old_links = rows(base.parent / 'source-native-link-occurrences.jsonl')
        self.assertEqual((len(old_links), sum(row['target_existing_glossary_term_ref'] is None for row in old_links)), (127, 72))
        self.assertEqual(len(rows(overlay.parent / 'native-target-resolution-overlays.jsonl')), 7)
        self.assertIs(self.manifest['raw_material_counters_advanced'], False)
        self.assertIs(self.manifest['old_records_rewritten_or_regenerated'], False)


if __name__ == '__main__': unittest.main()
