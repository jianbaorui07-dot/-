"""Real fixed LFS source records, literal field spans and zero/null/identifier boundaries."""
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
import distill_moma_artist_metadata as producer
import validate_moma_artist_metadata as auditor


def fingerprints(paths):
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


class MoMAArtistMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/moma/artist-metadata-001'
        cls.m, cls.g = producer.frozen(cls.output / 'manifest.json')
        cls.plan = ROOT / cls.m['plan']; cls.p = json.loads(cls.plan.read_bytes())
        cls.payload = ROOT / cls.p['metadata_payload']['payload_cache']; cls.raw = cls.payload.read_bytes(); cls.text = cls.raw.decode()
        cls.source = json.loads(cls.raw)
        cls.profiles = {r['source_ConstituentID_original']: r for r in cls.g['artist-profiles.jsonl']}
        cls.values = {r['value_id']: r for r in cls.g['typed-value-aliases.jsonl']}
        cls.facts = {r['fact_id']: r for r in cls.g['field-facts.jsonl']}
        cls.frozen_cooper = list((ROOT / 'catalog/distilled/cooperhewitt').glob('*/*'))
        cls.frozen_cooper += list((ROOT / 'scripts').glob('*cooperhewitt*.py'))
        cls.frozen_before = fingerprints(p for p in cls.frozen_cooper if p.is_file())

    @classmethod
    def tearDownClass(cls):
        if fingerprints(p for p in cls.frozen_cooper if p.is_file()) != cls.frozen_before:
            raise AssertionError('An accepted Cooper Hewitt source artifact or auditor changed')

    def test_complete_independent_audit_keeps_full_source_scale_separate_from_selected_metadata(self):
        r = auditor.validate(self.output); c = r['counts_checked']
        self.assertEqual(c, {'new_source_artist_metadata_profiles': 26, 'original_field_occurrences': 234,
            'exact_typed_json_values': 158, 'original_null_field_occurrences': 18, 'original_zero_EndDate_values': 8,
            'original_Wiki_QID_assertions': 18, 'original_ULAN_assertions': 17,
            'full_source_artist_rows_verified_not_all_delivered': 15999, 'new_aesthetic_essays_or_human_preference_votes': 0})
        self.assertEqual(r['source_network_calls'], 0)
        self.assertEqual(len(self.profiles), 26)
        self.assertEqual(self.m['publisher_claims_original_separate_from_observation']['research_artwork_dataset_records'], 160928)
        self.assertEqual(self.m['new_original_images_archived'], 0)

    def test_every_actual_record_and_field_has_the_original_global_JSON_and_UTF8_value_span(self):
        for profile in self.profiles.values():
            source = self.source[profile['source_row_index']]
            self.assertEqual(profile['source_fields_original'], source)
            self.assertEqual(profile['source_key_order_original'], list(source))
            record = profile['source_record_span']
            self.assertEqual(json.loads(self.raw[record['utf8_byte_start']:record['utf8_byte_end']]), source)
            self.assertEqual(json.loads(self.text[record['unicode_start']:record['unicode_end']]), source)
            for field, fid in zip(profile['source_key_order_original'], profile['field_fact_ids_in_original_order']):
                fact = self.facts[fid]; span = fact['source_provenance']['source_value_span']; raw = self.raw[span['utf8_byte_start']:span['utf8_byte_end']]
                self.assertEqual(fact['source_field_original'], field)
                self.assertEqual(json.loads(raw), source[field])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), span['exact_source_sha256'])
                self.assertEqual(self.values[fact['typed_value_id']]['value_original'], source[field])
        self.assertEqual(self.profiles[4154]['source_fields_original']['DisplayName'], 'Josef Müller-Brockmann')

    def test_original_zero_dates_null_identifiers_and_studio_record_are_not_completed_or_reclassified(self):
        self.assertEqual(self.profiles[2005]['source_fields_original']['EndDate'], 0)
        studio = self.profiles[32472]['source_fields_original']
        self.assertEqual(studio['DisplayName'], 'Experimental Jetset'); self.assertEqual(studio['ArtistBio'], 'Dutch, est. 1997')
        self.assertEqual(studio['BeginDate'], 1997); self.assertIsNone(studio['Gender']); self.assertIsNone(studio['Wiki QID']); self.assertIsNone(studio['ULAN'])
        self.assertFalse(self.profiles[32472]['profession_individual_status_or_external_identity_inferred'])
        self.assertIsNone(self.profiles[6289]['source_fields_original']['Wiki QID'])
        self.assertEqual(len({producer.value_id(v) for v in (None, 0, False, '0')}), 4)
        zero = self.values[producer.value_id(0)]; null = self.values[producer.value_id(None)]
        self.assertEqual((zero['json_value_kind'], null['json_value_kind']), ('integer', 'null'))
        self.assertEqual(len(null['source_fact_ids_in_order']), 18)

    def test_literal_identifiers_are_original_source_assertions_without_external_alias_or_target_fetch(self):
        ids = self.g['identifier-assertions.jsonl']; self.assertEqual(len(ids), 35)
        for row in ids:
            fact = self.facts[row['source_field_fact_id']]
            self.assertEqual(row['profile_id'], fact['profile_id'])
            self.assertEqual(row['source_namespace_original'], fact['source_field_original'])
            self.assertEqual(row['identifier_original'], self.values[fact['typed_value_id']]['value_original'])
            self.assertFalse(row['cross_source_identity_or_alias_verified']); self.assertFalse(row['external_target_fetched'])
        known = [r for r in ids if r['profile_id'] == self.profiles[32468]['sample_id']]
        self.assertEqual([(r['source_namespace_original'], r['identifier_original']) for r in known], [('Wiki QID', 'Q383244')])

    def test_metadata_waiver_never_clears_native_or_existing_external_quote_holds(self):
        row = self.g['license-context.jsonl'][0]
        self.assertTrue(row['dataset_specific_waiver_and_image_exclusion_checked'])
        self.assertFalse(row['images_fonts_artwork_and_external_web_essays_licensed_by_this_grant'])
        self.assertFalse(row['existing_external_quote_holds_cleared'])
        self.assertFalse(row['source_contact_or_README_instructions_executed'])
        self.assertEqual(self.p['large_source_payloads_not_downloaded']['Artworks.json']['bytes'], 145228161)
        self.assertEqual(self.p['large_source_payloads_not_downloaded']['Artworks.csv']['bytes'], 73425512)
        self.assertEqual(self.m['new_human_preference_votes'], 0); self.assertEqual(self.m['model_training'], 'not_performed')

    def test_readonly_repeat_checks_sources_scripts_anchor_and_outputs_without_regeneration(self):
        paths = list(self.output.iterdir()) + [self.payload, self.plan]
        paths += [ROOT / self.p['cache'] / r['git_blob_sha'] for r in self.p['files'].values()]
        before = fingerprints(paths); stream = io.StringIO()
        with contextlib.redirect_stdout(stream): producer.build(self.plan, self.output)
        self.assertEqual(json.loads(stream.getvalue())['state'], 'unchanged_after_exact_LFS_grant_selected_rows_plan_scripts_anchor_and_output_sha_verification')
        self.assertEqual(fingerprints(paths), before)
        with patch.object(producer, 'SCRIPTS', producer.SCRIPTS[:1]), self.assertRaisesRegex(ValueError, 'new output version'):
            producer.build(self.plan, self.output)

    def test_changed_source_qualification_or_complete_LFS_bytes_are_rejected_without_network_or_writes(self):
        real = Path.read_bytes
        for target in (self.plan, self.payload):
            def altered(path, *args, **kwargs):
                raw = real(path, *args, **kwargs)
                return raw + b'\n' if path.resolve() == target.resolve() else raw
            with self.subTest(target=target.name), patch.object(Path, 'read_bytes', altered), self.assertRaises(ValueError):
                producer.inputs(self.plan)
        self.assertEqual(hashlib.sha256(self.payload.read_bytes()).hexdigest(), self.p['metadata_payload']['payload_sha256'])

    def test_independent_auditor_rejects_ID_type_null_zero_span_alias_counter_and_permission_mutations(self):
        real = auditor.frozen
        cases = ['string_ID', 'filled_null', 'filled_zero_date', 'studio_person_inference', 'wrong_UTF8_span', 'null_zero_alias',
            'identifier_target_fetched', 'external_identity_alias', 'duplicate_profile', 'source_key_order', 'publisher_as_delivered', 'boolean_zero_count', 'native_licence', 'old_quote_clearance']
        for case in cases:
            def altered(path):
                m, g = real(path)
                if path.resolve() != (self.output / 'manifest.json').resolve(): return m, g
                m, g = copy.deepcopy(m), copy.deepcopy(g)
                profile = next(r for r in g['artist-profiles.jsonl'] if r['source_ConstituentID_original'] == 32472)
                if case == 'string_ID': g['artist-profiles.jsonl'][0]['source_ConstituentID_original'] = str(g['artist-profiles.jsonl'][0]['source_ConstituentID_original'])
                elif case == 'filled_null': profile['source_fields_original']['Gender'] = 'male'
                elif case == 'filled_zero_date': next(r for r in g['artist-profiles.jsonl'] if r['source_ConstituentID_original'] == 2005)['source_fields_original']['EndDate'] = 1995
                elif case == 'studio_person_inference': profile['profession_individual_status_or_external_identity_inferred'] = True
                elif case == 'wrong_UTF8_span': g['field-facts.jsonl'][0]['source_provenance']['source_value_span']['utf8_byte_start'] += 1
                elif case == 'null_zero_alias': next(r for r in g['typed-value-aliases.jsonl'] if r['value_original'] is None)['value_original'] = 0
                elif case == 'identifier_target_fetched': g['identifier-assertions.jsonl'][0]['external_target_fetched'] = True
                elif case == 'external_identity_alias': g['identifier-assertions.jsonl'][0]['cross_source_identity_or_alias_verified'] = True
                elif case == 'duplicate_profile': g['artist-profiles.jsonl'].append(copy.deepcopy(g['artist-profiles.jsonl'][0]))
                elif case == 'source_key_order': profile['source_key_order_original'] = sorted(profile['source_key_order_original'])
                elif case == 'publisher_as_delivered': m['counts']['new_source_artist_metadata_profiles'] = 15999
                elif case == 'boolean_zero_count': m['new_network_bytes'] = False
                elif case == 'native_licence': g['license-context.jsonl'][0]['images_fonts_artwork_and_external_web_essays_licensed_by_this_grant'] = True
                else: g['license-context.jsonl'][0]['existing_external_quote_holds_cleared'] = True
                return m, g
            with self.subTest(case=case), patch.object(auditor, 'frozen', side_effect=altered), self.assertRaises((AssertionError, KeyError)):
                auditor.validate(self.output)


if __name__ == '__main__': unittest.main()
