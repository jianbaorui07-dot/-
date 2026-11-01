import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_google_fonts_source_profile_links import checked
from distill_rico_annotation_metadata import digest
from google_fonts_family_notice_plural import complete_copyright_prefix, literal_metadata_fields
from google_fonts_source_profile_resolution_ancestry_v5 import verified_six_resolution_ancestry


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def resolve(reference):
    row = next(r for r in rows(ROOT / reference['path']) if r.get('sample_id', r.get('profile_id')) == reference['record_id'])
    if digest(row) != reference['record_sha256']:
        raise ValueError('Changed immutable record')
    return row


class DefinitionAndSharedContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = json.loads((ROOT / 'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-007-plan.json').read_bytes())
        cls.output = ROOT / cls.plan['source_provenance_and_resolution_output']
        cls.expected = cls.plan['frozen_prior_source_profile_resolution_manifests']
        cls.entries = []
        for mf, h in cls.expected.items():
            m, g = checked(ROOT / mf, h)
            cls.entries.append((mf, h, m, g))
        cls.knowledge = cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests']
        cls.profiles = cls.plan['accepted_prior_source_only_parent_manifests']
        cls.texts = {}
        for source in cls.plan['sources']:
            raw = (ROOT / cls.plan['cache'] / source['git_blob_sha']).read_bytes()
            assert len(raw) == source['bytes'] and hashlib.sha256(raw).hexdigest() == source['sha256']
            assert hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == source['git_blob_sha']
            cls.texts[source['path']] = raw.decode()

    def ancestry(self, entries=None, expected=None):
        return verified_six_resolution_ancestry(self.entries if entries is None else entries, self.expected if expected is None else expected, self.knowledge, self.profiles)

    def test_Meddon_complete_original_C_quoted_metadata_and_unquoted_notice_stay_distinct(self):
        source = self.texts['ofl/meddon/METADATA.pb']
        notice = self.texts['ofl/meddon/OFL.txt']
        field = next(r for r in literal_metadata_fields(source)['literal_scalar_fields_original'] if r['source_field_original'] == 'copyright')
        self.assertEqual(field['decoded_value_original'], "Copyright (c) 2011 by Vernon Adams (vern@newtypography.co.uk) with Reserved Font Name 'Meddon'. All rights reserved.")
        self.assertEqual(field['source_lexeme_original'].count(chr(92) + chr(39)), 2)
        prefix = complete_copyright_prefix(notice)['notice_copyright_prefix_original']
        self.assertEqual(prefix, 'Copyright (c) 2010, 2011 by vernon adams (vern@newtypography.co.uk),\nwith Reserved Font Name Meddon.')
        context = rows(self.output / 'original-C-and-unquoted-notice-name-contexts.jsonl')[0]
        self.assertEqual(context['notice_RFN_name_quote_characters_original'], [])
        self.assertEqual(context['original_variant_copyright_field_occurrence']['source_field_original'], field)
        for position in context['source_C_escaped_apostrophe_occurrence_spans_in_original_metadata_lexeme']:
            self.assertEqual(source[position['unicode_start']:position['unicode_end']], chr(92) + chr(39))
        self.assertIs(context['metadata_or_notice_name_quotes_date_case_or_rights_wording_repaired'], False)

    def test_Goldman_complete_definition_preserves_two_three_byte_U2014_spans(self):
        row = rows(self.output / 'original-notice-definition-punctuation-contexts.jsonl')[0]
        text = self.texts['ofl/goldman/OFL.txt']
        paragraph = row['original_complete_definition_paragraph']
        position = row['source_notice_definition_paragraph_span']
        self.assertEqual(text[position['unicode_start']:position['unicode_end']], paragraph)
        self.assertEqual(text.encode()[position['utf8_byte_start']:position['utf8_byte_end']], paragraph.encode())
        self.assertEqual(len(paragraph.splitlines()), 4)
        self.assertEqual(paragraph.count('—'), 2)
        self.assertTrue(paragraph.endswith('new environment.'))
        for position in row['source_original_U2014_definition_punctuation_spans']:
            self.assertEqual((position['unicode_end']-position['unicode_start'], position['utf8_byte_end']-position['utf8_byte_start']), (1,3))
            self.assertEqual(text[position['unicode_start']:position['unicode_end']], '—')
        original = row['family_specific_notice_reference']['sha256']
        self.assertEqual(original, hashlib.sha256(text.encode()).hexdigest())
        self.assertNotEqual(original, hashlib.sha256(text.replace('—', '--').encode()).hexdigest())
        self.assertIs(row['original_notice_punctuation_normalized_or_hash_equivalence_claimed'], False)
        self.assertIs(row['legal_grant_equivalence_native_rights_or_restriction_waiver_inferred'], False)

    def test_classification_repetition_category_and_subset_claims_remain_separate(self):
        contexts = rows(self.output / 'original-literal-classification-contexts.jsonl')
        self.assertEqual(len(contexts), 3)
        meddon = next(r for r in contexts if r['source_family_name_original'] == 'Meddon')
        self.assertEqual([(r['source_field_original']['source_field_occurrence_ordinal'],r['source_field_original']['decoded_value_original']) for r in meddon['original_extended_classification_field_occurrences']], [(0,'DISPLAY'),(1,'HANDWRITING')])
        self.assertEqual(sum(len(r['original_extended_classification_field_occurrences']) for r in contexts), 6)
        rubik = next(r for r in contexts if r['source_family_name_original'] == 'Rubik Mono One')
        self.assertEqual([(r['source_field_original']['source_field_original'],r['source_field_original']['decoded_value_original']) for r in rubik['original_extended_classification_field_occurrences']], [('stroke','SANS_SERIF'),('classifications','MONOSPACE')])
        self.assertIs(rubik['repeated_fields_collapsed_category_replaced_or_glyph_coverage_visual_style_inferred'], False)
        notice = complete_copyright_prefix(self.texts['ofl/rubikmonoone/OFL.txt'])
        self.assertEqual(notice['notice_original_line_ending_counts']['crlf'], 93)

    def test_six_manifest_ancestry_preserves_twenty_seven_edges_twenty_five_indexes(self):
        value = self.ancestry()
        self.assertEqual((value['old_resolution_manifest_count'],len(value['old_resolved_mention_identities']),value['old_context_resolution_indexes']), (6,27,25))
        with self.assertRaises(ValueError):
            self.ancestry(entries=self.entries[:5])
        changed = copy.deepcopy(self.entries)
        changed[5][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'].pop(next(iter(self.expected)))
        with self.assertRaises(ValueError):
            self.ancestry(entries=changed)
        changed = dict(self.expected)
        changed[next(reversed(changed))] = '0' * 64
        with self.assertRaises(ValueError):
            self.ancestry(expected=changed)

    def test_duplicate_mention_or_native_promotion_cannot_enter_frozen_sixth_ancestry(self):
        changed = copy.deepcopy(self.entries)
        changed[5][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref'] = changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):
            self.ancestry(entries=changed)
        changed = copy.deepcopy(self.entries)
        changed[5][2]['new_native_original_files'] = 1
        with self.assertRaises(ValueError):
            self.ancestry(entries=changed)

    def test_three_new_mentions_share_two_ordered_contexts_and_all_actual_refs_resolve(self):
        links = rows(self.output / 'original-unresolved-profile-resolution-overlays.jsonl')
        indexes = rows(self.output / 'original-context-resolution-index-deltas.jsonl')
        self.assertEqual((len(links),len(indexes)), (3,2))
        self.assertEqual(sorted(len(r['new_original_unresolved_resolution_refs_in_original_order']) for r in indexes), [1,2])
        shared = [r for r in links if r['source_name_original'] in ('Rubik Mono One','Goldman')]
        self.assertEqual(len(shared), 2)
        self.assertEqual(shared[0]['original_source_context_ref'],shared[1]['original_source_context_ref'])
        starts = [resolve(r['original_source_font_mention_ref'])['source_name_span']['unicode_start'] for r in shared]
        self.assertLess(starts[0], starts[1])
        old = self.ancestry()
        self.assertFalse({digest(r['original_source_font_mention_ref']) for r in links} & old['old_resolved_mention_identities'])
        self.assertEqual((len(old['old_resolved_mention_identities'])+len(links),old['old_context_resolution_indexes']+len(indexes)), (30,27))
        profiles = rows(ROOT / self.plan['source_only_profile_output'] / 'family-profiles.jsonl')
        self.assertEqual(sum(len(r['font_variants']) for r in profiles), 4)
        self.assertTrue(all(not r['axes'] and r['native_font_availability_rechecked'] is False for r in profiles))
        count = 0
        def walk(value):
            nonlocal count
            if isinstance(value,dict):
                if set(value) == {'source_manifest','path','record_id','record_sha256'}:
                    resolve(value);count += 1
                for child in value.values():
                    walk(child)
            elif isinstance(value,list):
                for child in value:
                    walk(child)
        manifest = json.loads((self.output / 'manifest.json').read_bytes())
        for entry in manifest['outputs']:
            for row in rows(self.output / entry['path']):
                walk(row)
        self.assertGreater(count, 25)


if __name__ == '__main__':
    unittest.main()
