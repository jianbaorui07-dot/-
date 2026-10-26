import json
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_emoji_styles import codepoints, identity_fields, build_openmoji, build_fluent, style_groups, reuse_openmoji, FLUENT, OPENMOJI


class EmojiStyleTests(unittest.TestCase):
    def test_shared_reference_reuse_rejects_changed_inputs_and_corrupted_observations(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory);data = b'{"source_row":0}\n';path = base/'openmoji-observations.jsonl';path.write_bytes(data)
            manifest = {'inputs': {OPENMOJI: 'catalog', 'unicode_reference': 'reference'},
                        'outputs': [{'path': path.name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}]}
            (base/'manifest.json').write_text(json.dumps(manifest))
            self.assertEqual(reuse_openmoji(base, 'catalog', 'reference'), [{'source_row': 0}])
            with self.assertRaisesRegex(ValueError, 'different source'):
                reuse_openmoji(base, 'changed', 'reference')
            path.write_bytes(b'{"source_row":1}\n')
            with self.assertRaises(ValueError):
                reuse_openmoji(base, 'catalog', 'reference')

    def reference(self):
        return {(0x263a,): {'sequence_id': 'smile-unqualified', 'qualification_status': 'unqualified', 'source_name': 'smile'},
                (0x263a, 0xfe0f): {'sequence_id': 'smile-qualified', 'qualification_status': 'fully-qualified', 'source_name': 'smile'}}

    def test_source_codepoint_glyph_disagreement_keeps_both_references_and_excludes_group(self):
        result = identity_fields((0x263a,), '☺️', self.reference())
        self.assertEqual(result['codepoint_field_reference_id'], 'smile-unqualified')
        self.assertEqual(result['glyph_reference_id'], 'smile-qualified')
        self.assertFalse(result['eligible_for_exact_style_grouping'])
        self.assertEqual(result['source_codepoints_hex'], ['263A'])
        self.assertEqual(result['source_glyph_codepoints_hex'], ['263A', 'FE0F'])

    def test_nonreference_source_extras_are_retained_without_name_matching(self):
        result = identity_fields((0xe001,), '\ue001', self.reference())
        self.assertIsNone(result['codepoint_field_reference_id'])
        self.assertEqual(result['identity_review_flags'], [])
        self.assertFalse(result['eligible_for_exact_style_grouping'])

    def test_source_codepoint_parsing_preserves_zwj_modifiers_and_exact_values(self):
        self.assertEqual(codepoints('1f469 1f3fd 200d 1f4bb', ' '), (0x1f469, 0x1f3fd, 0x200d, 0x1f4bb))
        self.assertEqual(codepoints('00a9', ' '), codepoints('a9', ' '))
        for value in ('110000', 'D800', 'not-hex', ''):
            with self.assertRaises(ValueError):
                codepoints(value, ' ')

    def open_fixture(self):
        metadata = {'sha256': 'a'*64, 'source_path': 'data/openmoji.json'}
        row = {'hexcode': '263A', 'emoji': '☺', 'openmoji_author': 'Source author', 'annotation': 'Source name', 'optional': None}
        assets = {'color/svg/263A.svg': {'source_path': 'color/svg/263A.svg', 'role': 'vector', 'sha256': 'b'*64}}
        return [row], assets, metadata, self.reference()

    def test_openmoji_author_nulls_and_vector_locator_are_preserved(self):
        args = self.open_fixture(); output = build_openmoji(*args)
        self.assertEqual(output[0]['source_annotation'], args[0][0])
        self.assertIsNone(output[0]['source_annotation']['optional'])
        self.assertEqual(output[0]['source_license'], 'CC-BY-SA-4.0')
        self.assertEqual(output[0]['attribution']['source_author'], 'Source author')
        self.assertEqual(output[0]['graphic_material']['role'], 'vector')

    def test_openmoji_duplicate_missing_or_uncovered_vectors_are_rejected(self):
        rows, assets, metadata, reference = self.open_fixture()
        with self.assertRaisesRegex(ValueError, 'absent or ambiguous'):
            build_openmoji(rows*2, assets, metadata, reference)
        assets['color/svg/263B.svg'] = {'role': 'vector'}
        with self.assertRaisesRegex(ValueError, 'covered exactly'):
            build_openmoji(rows, assets, metadata, reference)

    def test_fluent_nested_skin_tone_assets_are_not_assigned_parent_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory); path = 'assets/Smile/metadata.json'; target = cache/FLUENT/path
            target.parent.mkdir(parents=True); target.write_text(json.dumps({'unicode': '263a', 'glyph': '☺', 'cldr': 'Source smile'}))
            direct = 'assets/Smile/Color/smile.svg'; nested = 'assets/Smile/Light Skin Tone/Color/smile.svg'
            assets = {path: {'role': 'annotation', 'source_path': path, 'sha256': 'a'*64}, direct: {'role': 'vector', 'source_path': direct}, nested: {'role': 'vector', 'source_path': nested}}
            spec = {'path': path, 'sha256': 'a'*64, 'direct_graphic_paths': [direct]}
            profiles = build_fluent([spec], cache, assets, self.reference())
            self.assertEqual([g['graphic_material']['source_path'] for g in profiles[0]['graphics']], [direct])
            spec['direct_graphic_paths'].append(nested)
            with self.assertRaisesRegex(ValueError, 'direct graphic slice'):
                build_fluent([spec], cache, assets, self.reference())

    def test_style_groups_require_exact_qualification_and_keep_independent_licenses(self):
        open_rows = build_openmoji(*self.open_fixture())
        profile = {'profile_id': 'profile', 'eligible_for_exact_style_grouping': True,
                   'codepoint_field_reference_id': 'smile-qualified', 'graphics': [{'source_style': '3D', 'graphic_material': {'role': 'image'}}]}
        groups = style_groups(open_rows, [profile], self.reference())
        self.assertEqual(groups[0]['openmoji_observation_ids'], [])
        profile['codepoint_field_reference_id'] = 'smile-unqualified'
        groups = style_groups(open_rows, [profile], self.reference())
        self.assertEqual(len(groups[0]['openmoji_observation_ids']), 1)
        self.assertEqual([g['source_license'] for g in groups[0]['graphic_references']], ['MIT', 'CC-BY-SA-4.0'])
        self.assertIsNone(groups[0]['human_preference_label']); self.assertFalse(groups[0]['visual_similarity_verified'])
        open_rows[0]['eligible_for_exact_style_grouping'] = False
        self.assertEqual(style_groups(open_rows, [profile], self.reference())[0]['openmoji_observation_ids'], [])


if __name__ == '__main__':
    unittest.main()
