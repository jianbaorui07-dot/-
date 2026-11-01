"""Official full URLs stay literal references to complete original paragraphs, without font inference."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import distill_google_fonts_guide_native_links_literal_urls as producer
import validate_google_fonts_guide_native_links_literal_urls as audit


class LiteralURLGuideGraph(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/guide-native-links-005'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes())
        cls.p = json.loads((ROOT / cls.m['plan']).read_bytes())
        cls.links = list(map(json.loads, (cls.output / 'source-native-link-occurrences.jsonl').read_text().splitlines()))

    def resolve(self, rr):
        row = next(row for row in map(json.loads, (ROOT / rr['path']).read_text().splitlines()) if row['sample_id'] == rr['record_id'])
        self.assertEqual(hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest(), rr['record_sha256'])
        return row

    def test_two_original_official_full_URLs_retain_exact_ids_labels_and_absolute_positions(self):
        self.assertEqual((self.m['counts']['selected_source_articles'], self.m['counts']['selected_complete_original_paragraph_occurrences'], len(self.links)), (1, 28, 2))
        self.assertEqual({row['source_link_native_term_id_original'] for row in self.links}, {'system_font_web_safe_font', 'open_type'})
        for row in self.links:
            self.assertEqual(row['source_literal_glossary_URI_format'], 'literal_absolute_official_knowledge_glossary_URL')
            self.assertEqual(row['source_link_URL_original'], 'https://fonts.google.com/knowledge/glossary/' + row['source_link_native_term_id_original'])
            article = self.resolve(row['source_article_ref'])
            receipt = self.p['source_small_text_receipts'][article['source_body_path']]
            raw = (ROOT / receipt['cache'] / receipt['git_blob_sha']).read_bytes()
            s = row['source_link_URL_span']
            self.assertEqual(raw[s['utf8_byte_start']:s['utf8_byte_end']].decode(), row['source_link_URL_original'])
            self.assertEqual(self.resolve(row['target_existing_glossary_term_ref'])['term_id_original'], row['source_link_native_term_id_original'])
            self.assertFalse(row['native_id_normalized_URL_decoded_or_metadata_alias_redirected'])

    def test_other_font_specimen_links_remain_inside_the_whole_original_paragraph_without_new_font_links(self):
        row = next(row for row in self.links if row['source_link_native_term_id_original'] == 'open_type')
        original = self.resolve(row['source_original_knowledge_ref'])['decoded_source_text_original']
        self.assertTrue(original.startswith('If you expect to use a lot of numbers,'))
        for font in ('Alegreya', 'Exo', 'Montserrat', 'Roboto', 'Spectral'):
            self.assertIn('https://fonts.google.com/specimen/' + font, original)
        self.assertEqual(original.count('https://fonts.google.com/specimen/'), 5)
        self.assertTrue(all('/specimen/' not in link['source_link_URL_original'] for link in self.links))
        self.assertEqual(self.m['new_native_original_files'], 0)
        self.assertEqual(self.m['new_original_knowledge_samples_or_occurrences'], 0)
        self.assertEqual(self.m['new_real_human_preference_votes'], 0)

    def test_repeat_preserves_original_URL_rows_and_all_four_accepted_prior_manifests(self):
        paths = [*self.output.iterdir(), *(ROOT / path for path in self.m['input_fingerprint']['prior_guide_native_link_manifests'])]
        before = {str(path): path.read_bytes() for path in paths}
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            producer.build(ROOT / self.m['plan'], self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_source_plan_parent_script_reference_and_output_SHA_verification')
        self.assertEqual({path: Path(path).read_bytes() for path in before}, before)

    def test_full_audit_rejects_URL_rewriting_shape_relabel_qualification_hash_change_and_coherent_link_loss(self):
        real = audit.frozen
        for kind in ('rewritten_URL', 'shape', 'qualification', 'lost_link'):
            def changed(path):
                m, g = real(path)
                if path.resolve() == (self.output / 'manifest.json').resolve():
                    m, g = copy.deepcopy(m), copy.deepcopy(g)
                    row = g['source-native-link-occurrences.jsonl'][0]
                    if kind == 'rewritten_URL':
                        row['source_link_URL_original'] = '/glossary/' + row['source_link_native_term_id_original']
                    elif kind == 'shape':
                        row['source_literal_glossary_URI_format'] = 'literal_relative_glossary_URL'
                    elif kind == 'qualification':
                        m['input_fingerprint']['literal_glossary_URI_qualification_sha256'] = '0' * 64
                    else:
                        g['source-native-link-occurrences.jsonl'].pop()
                        m['counts']['original_native_paragraph_link_occurrences'] -= 1
                        m['counts']['exact_native_target_link_occurrences'] -= 1
                return m, g
            with self.subTest(kind=kind), patch.object(audit, 'frozen', side_effect=changed), self.assertRaises(AssertionError):
                audit.validate(self.output)


if __name__ == '__main__':
    unittest.main()
