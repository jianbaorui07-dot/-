"""Whole developer pointer isolation and exact relative-axis source boundaries."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_google_fonts_glossary_axis_controls_spacing_source import body_parts
import validate_google_fonts_glossary_axis_controls_spacing as audit
POINTER_SCOPE='complete_original_spacing_developer_implementation_resource_pointer_inert_not_standalone_aesthetic_knowledge'


class SpacingAxes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=ROOT/'catalog/distilled/google-fonts-knowledge/glossary-original-030';cls.m=json.loads((cls.output/'manifest.json').read_bytes());cls.p=json.loads((ROOT/cls.m['plan']).read_bytes());cls.q=json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes())
        cls.g={r['path']:[json.loads(l) for l in (cls.output/r['path']).read_text().splitlines()] for r in cls.m['outputs']};cls.terms={r['term_id_original']:r for r in cls.g['source-glossary-terms.jsonl']};cls.contexts=cls.g['original-axis-control-contexts.jsonl'];cls.apis={r['term_id_original']:r for r in cls.contexts if r.get('source_data_cell_count')==4}

    def body(self,term):
        p=self.terms[term]['source_body_path'];return (ROOT/self.p['cache']/self.p['sources'][p]['git_blob_sha']).read_bytes().decode()

    def prose(self,term):
        cs=[r for r in self.q['source_axis_control_contexts'] if r['term_id_original']==term];return [t for t,_ in body_parts(self.body(term),cs,term)[0]]

    def profile(self,name):
        s=self.p['caption_metadata_targets'][name];return next(r for r in map(json.loads,(ROOT/s['profile_reference']['path']).read_text().splitlines()) if r['name']==name)

    def test_twenty_three_complete_new_samples_and_nine_source_contexts_keep_five_API_text_reuses(self):
        self.assertEqual((len(self.g['original-knowledge.jsonl']),len(self.g['knowledge-occurrences.jsonl'])),(23,23));self.assertEqual(len(self.contexts),9);self.assertEqual(len(self.apis),8);self.assertEqual(sum(r['exact_prior_or_in_batch_API_context_markup_ref'] is not None for r in self.apis.values()),5)

    def test_complete_terminal_SPAC_developer_pointer_is_inert_and_never_standalone_aesthetic_prose(self):
        rows=[r for r in self.contexts if r['scope']==POINTER_SCOPE];self.assertEqual(len(rows),1);r=rows[0]
        self.assertTrue(r['original_source_markup'].startswith('For font developers, Google Fonts has commissioned'))
        self.assertTrue(r['original_source_markup'].endswith('(https://github.com/googlefonts/roboto-flex-spacing-axis-demo).'))
        self.assertFalse(r['developer_resource_pointer_promoted_to_standalone_knowledge_or_source_candidate']);self.assertFalse(r['external_reference_implementation_or_tools_downloaded_or_executed']);self.assertFalse(r['source_context_promoted_to_standalone_paragraph_or_preference_vote'])
        self.assertEqual(len(self.prose('spac_axis')),4);self.assertTrue(all('For font developers' not in t for t in self.prose('spac_axis')))

    def test_API_values_keep_family_relative_percentages_negative_minimum_and_decimal_step(self):
        expected={'jitt_axis':['0','0','100','1'],'morf_axis':['0','0','60','1'],'rond_axis':['0','0','100','1'],'scan_axis':['0','-100','100','1'],'shadowlength_axis':['50','0','100','1'],'shrp_axis':['0','0','100','1'],'spac_axis':['0','-100','100','0.1'],'volm_axis':['0','0','100','1']}
        self.assertEqual({k:r['source_data_values_original'] for k,r in self.apis.items()},expected)
        self.assertTrue(all(r['different_native_axes_or_parameter_semantics_merged'] is False for r in self.apis.values()))

    def test_declared_Tiny5_axes_and_family_ranges_do_not_certify_native_randomization_or_overwrite_source(self):
        self.assertEqual({a['tag'] for a in self.profile('Tiny5')['axes']},{'BLED','JITT','ROND','wdth','wght'})
        self.assertEqual(next(a for a in self.profile('Workbench')['axes'] if a['tag']=='SCAN')['min_value'],-53.0)
        self.assertEqual(next(a for a in self.profile('Shantell Sans')['axes'] if a['tag']=='SPAC')['min_value'],0.0)
        self.assertEqual(self.apis['scan_axis']['source_data_values_original'][1],'-100');self.assertEqual(self.apis['spac_axis']['source_data_values_original'][1],'-100')
        self.assertTrue(all(r['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'] is False for r in self.g['caption-font-metadata-reference-links.jsonl']))

    def test_JITT_randomized_claim_MORF_some_glyph_movement_and_ROND_similar_but_distinct_are_whole(self):
        self.assertIn('randomized rather than uniform',self.prose('jitt_axis')[2]);self.assertIn('dot-matrix or thermal printers',self.prose('jitt_axis')[1]);self.assertTrue(self.prose('morf_axis')[0].endswith('letterform. '));self.assertIn('Some [glyphs]',self.prose('morf_axis')[1]);self.assertIn('similar, but subtly different',self.prose('rond_axis')[1])

    def test_SHLN_preserves_straight_quotes_external_Honk_URL_and_family_relative_maximum(self):
        self.assertTrue(self.body('shadowlength_axis').startswith('"Shadow Length"'));self.assertIn('https://github.com/EkType/Honk',self.body('shadowlength_axis'));self.assertIn('default value of 50%',self.prose('shadowlength_axis')[1]);self.assertIn('relative to each family’s design',self.prose('shadowlength_axis')[2])
        self.assertIn('adjacent point also shifts down ever so slightly',self.prose('shrp_axis')[1]);self.assertIn('undershoot',self.prose('shrp_axis')[1]);self.assertIn('conceptually the opposite',self.prose('shrp_axis')[3])

    def test_SPAC_source_tandem_wording_missing_space_decimal_example_and_software_qualifier_are_unrepaired(self):
        p=self.prose('spac_axis');self.assertTrue(p[1].endswith('and Spacing in tandem. '));self.assertIn('zero,the minimum',p[2]);self.assertIn('97.5%',p[2]);self.assertIn('often much more fine-grained',p[3]);self.assertIn('do not provide built-in support for tracking yet do support variable fonts',p[3]);self.assertIn('Therefore, Manipulating',self.prose('scan_axis')[0])

    def test_whole_source_bodies_reconstruct_once_with_developer_pointer_separate_from_four_SPAC_paragraphs(self):
        rows={(name,r['sample_id']):r for name,group in self.g.items() for r in group};names={r['sample_id']:t for t,r in self.terms.items()}
        for c in self.g['term-training-contexts.jsonl']:
            t=self.body(names[c['source_glossary_term_ref']['record_id']]);pieces=[]
            for b in c['source_block_refs_in_original_order']:
                rr=b['source_record_ref'];r=rows[(Path(rr['path']).name,rr['record_id'])];s=r.get('source_span',r.get('source_figure_span'));pieces.append((s['unicode_start'],t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'],g['source_gap_lexeme_original']) for g in c['original_whitespace_gap_contexts']);self.assertEqual(''.join(v for _,v in sorted(pieces)).encode(),t.encode())

    def test_full_independent_audit_rejects_executed_or_promoted_developer_pointer(self):
        real=audit.base.frozen
        for key in ('external_reference_implementation_or_tools_downloaded_or_executed','developer_resource_pointer_promoted_to_standalone_knowledge_or_source_candidate'):
            def changed(path):
                m,g=real(path)
                if path.resolve()==(self.output/'manifest.json').resolve():
                    g=copy.deepcopy(g);next(r for r in g['original-axis-control-contexts.jsonl'] if r['scope']==POINTER_SCOPE)[key]=True
                return m,g
            with self.subTest(key=key),patch.object(audit.base,'frozen',side_effect=changed):
                with self.assertRaises(AssertionError):audit.validate(self.output)


if __name__=='__main__':unittest.main()
