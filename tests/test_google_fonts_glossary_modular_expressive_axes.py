"""Original source qualifiers, unlinked caption and unavailable-declaration boundaries."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from validate_google_fonts_glossary_axis_controls_table_spacing_source import body_parts
import validate_google_fonts_glossary_axis_controls_table_spacing as audit


class ModularAxes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = ROOT / 'catalog/distilled/google-fonts-knowledge/glossary-original-029'
        cls.m = json.loads((cls.output / 'manifest.json').read_bytes()); cls.p = json.loads((ROOT / cls.m['plan']).read_bytes()); cls.q = json.loads((ROOT / cls.p['source_scope_qualification']).read_bytes())
        cls.g = {r['path']: [json.loads(l) for l in (cls.output / r['path']).read_text().splitlines()] for r in cls.m['outputs']}
        cls.terms = {r['term_id_original']: r for r in cls.g['source-glossary-terms.jsonl']}; cls.apis = {r['term_id_original']: r for r in cls.g['original-axis-control-contexts.jsonl']}

    def body(self, term):
        p = self.terms[term]['source_body_path']; return (ROOT / self.p['cache'] / self.p['sources'][p]['git_blob_sha']).read_bytes().decode()

    def prose(self, term):
        cs = [r for r in self.q['source_axis_control_contexts'] if r['term_id_original'] == term]; return [t for t, _ in body_parts(self.body(term), cs, term)[0]]

    def profile(self, name):
        spec = self.p['caption_metadata_targets'][name]; return next(r for r in map(json.loads, (ROOT / spec['profile_reference']['path']).read_text().splitlines()) if r['name'] == name)

    def test_twenty_three_new_prose_twenty_five_occurrences_preserve_near_prefix_and_exact_existing_intro(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']), len(self.g['knowledge-occurrences.jsonl'])), (23, 25)); self.assertEqual(len(self.q['exact_prior_prose_reuse_occurrences']), 2)
        self.assertIn('that are related', self.prose('elxp_axis')[3]); self.assertNotIn('that are related', self.prose('elsh_axis')[2]); self.assertNotEqual(self.prose('elxp_axis')[3], self.prose('elsh_axis')[2])
        self.assertEqual(self.prose('elsh_axis')[-1], 'This axis was first introduced in the [Handjet](https://fonts.google.com/specimen/Handjet) typeface.')

    def test_allzero_INFM_API_remains_literal_and_four_shared_table_contexts_keep_separate_terms(self):
        expected = {'elsh_axis': ['0','0','100','0.1'], 'elxp_axis': ['0','0','100','1'], 'enla_axis': ['0','0','100','0.01'], 'flar_axis': ['0','0','100','1'],
                    'gdop_axis': ['100','0','100','1'], 'geom_axis': ['0','0','100','10'], 'hexp_axis': ['0','0','100','0.1'], 'infm_axis': ['0','0','0','0']}
        self.assertEqual({k:r['source_data_values_original'] for k,r in self.apis.items()}, expected)
        self.assertEqual(sum(r['exact_prior_or_in_batch_API_context_markup_ref'] is not None for r in self.apis.values()), 4)
        self.assertEqual(len({r['source_glossary_term_ref']['record_id'] for r in self.apis.values()}), 8)
        self.assertTrue(all(r['different_native_axes_or_parameter_semantics_merged'] is False for r in self.apis.values()))

    def test_metadata_declared_ranges_or_absent_declarations_never_promote_caption_to_native_axis_proof(self):
        self.assertEqual(next(a for a in self.profile('Handjet')['axes'] if a['tag']=='ELSH')['max_value'],16.0)
        self.assertEqual(next(a for a in self.profile('Shantell Sans')['axes'] if a['tag']=='INFM')['max_value'],100.0)
        self.assertEqual([a['tag'] for a in self.profile('Briem Hand')['axes']],['wght']); self.assertEqual(self.profile('Cal Sans')['axes'],[])
        self.assertTrue(all(r['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'] is False for r in self.g['caption-font-metadata-reference-links.jsonl']))

    def test_plain_Junicode_caption_is_kept_without_fabricated_anchor_registry_alias_or_URL(self):
        self.assertIn('<figcaption>Typeface: Junicode</figcaption>',self.body('enla_axis'))
        self.assertEqual(self.m['counts']['original_inside_figure_caption_occurrences'],8); self.assertEqual(len(self.g['caption-source-anchor-contexts.jsonl']),7)
        self.assertEqual(len(self.g['caption-font-metadata-reference-links.jsonl']),7); self.assertNotIn('Junicode',self.p['caption_metadata_targets'])
        self.assertEqual({r['metadata_target_review_state_before_current_PR'] for r in self.g['caption-font-metadata-reference-links.jsonl']},{'accepted_on_prior_main','new_source_only_metadata_independently_validated_for_same_current_PR'})

    def test_ENLA_whole_scale_versus_reshape_stroke_weight_and_sentence_initial_conditions_remain(self):
        p=self.prose('enla_axis');self.assertIn('medieval scribes',p[0]);self.assertIn('At 0 (Normal)',p[1]);self.assertIn('Rather than simply scaling up',p[1]);self.assertIn('stroke weight stays consistent',p[1]);self.assertIn('but it can be applied to any',p[2])

    def test_GEOM_gradual_and_fixed_increment_statements_and_GDOP_source_defaults_remain_unreconciled(self):
        p=self.prose('geom_axis');self.assertIn('gradual reshaping',p[0]);self.assertIn('character swaps',p[0]);self.assertIn('fixed increments rather than a smooth continuum',p[1]);self.assertIn('can reduce',p[2]);self.assertIn('At its default value of 100',self.prose('gdop_axis')[1]);self.assertIn('defaults to its maximum rather than its minimum',self.prose('gdop_axis')[2])

    def test_HEXP_substantive_Arabic_qualification_keeps_external_link_and_INFM_context_and_name_are_exact(self):
        p=self.prose('hexp_axis');self.assertIn('in joined writing models',p[0]);self.assertIn('in disconnected writing models',p[0]);self.assertIn('chief concern is legibility',p[1]);self.assertIn('specifically with the Arabic script',p[1]);self.assertIn('https://material.io/blog/readex-pro-legibility-arabic-type-design',p[1]);self.assertNotIn('inert-resource-pointer-contexts.jsonl',self.g)
        self.assertEqual(self.terms['infm_axis']['source_term_name_original'],'Axis: Informality axis (INFM)');self.assertIn('context-aware',self.prose('infm_axis')[1]);self.assertTrue(self.prose('infm_axis')[1].endswith('in tandem. '))

    def test_all_eight_source_bodies_reconstruct_once_including_caption_whitespace_and_shared_contexts(self):
        rows={(name,r['sample_id']):r for name,group in self.g.items() for r in group};names={r['sample_id']:t for t,r in self.terms.items()}
        for c in self.g['term-training-contexts.jsonl']:
            t=self.body(names[c['source_glossary_term_ref']['record_id']]);pieces=[]
            for b in c['source_block_refs_in_original_order']:
                rr=b['source_record_ref'];r=rows[(Path(rr['path']).name,rr['record_id'])];s=r.get('source_span',r.get('source_figure_span'));pieces.append((s['unicode_start'],t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((r['source_gap_span']['unicode_start'],r['source_gap_lexeme_original']) for r in c['original_whitespace_gap_contexts']);self.assertEqual(''.join(v for _,v in sorted(pieces)).encode(),t.encode())

    def test_full_independent_auditor_rejects_INFM_range_replacement_or_caption_native_claim(self):
        real=audit.base.frozen
        for kind in ('range','native'):
            def changed(path):
                m,g=real(path)
                if path.resolve()==(self.output/'manifest.json').resolve():
                    g=copy.deepcopy(g)
                    if kind=='range':next(r for r in g['original-axis-control-contexts.jsonl'] if r['term_id_original']=='infm_axis')['source_data_values_original'][2]='100'
                    else:g['caption-font-metadata-reference-links.jsonl'][0]['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified']=True
                return m,g
            with self.subTest(kind=kind),patch.object(audit.base,'frozen',side_effect=changed):
                with self.assertRaises(AssertionError):audit.validate(self.output)


if __name__=='__main__': unittest.main()
