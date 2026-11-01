"""Exact rotation reuse, held caption names and inert source sample-text metadata."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from google_fonts_family_sample_text import literal_metadata_fields
from google_fonts_family_language_comments import literal_metadata_fields as old_metadata
from validate_google_fonts_glossary_axis_controls_table_spacing_source import body_parts
import validate_google_fonts_glossary_rotations_time as audit


class RotationsTime(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=ROOT/'catalog/distilled/google-fonts-knowledge/glossary-original-031';cls.m=json.loads((cls.output/'manifest.json').read_bytes());cls.p=json.loads((ROOT/cls.m['plan']).read_bytes());cls.q=json.loads((ROOT/cls.p['source_scope_qualification']).read_bytes());cls.g={r['path']:[json.loads(l) for l in (cls.output/r['path']).read_text().splitlines()] for r in cls.m['outputs']};cls.terms={r['term_id_original']:r for r in cls.g['source-glossary-terms.jsonl']};cls.apis={r['term_id_original']:r for r in cls.g['original-axis-control-contexts.jsonl']};cls.spec=cls.p['caption_metadata_targets']['Wavefont'];cls.meta_report=json.loads((ROOT/cls.spec['independent_validation']).read_bytes());cls.original=cls.meta_report['metadata_original_source_contexts'][0];cls.cache=ROOT/cls.spec['original_source_cache'];cls.metadata=(cls.cache/cls.original['metadata_reference']['git_blob_sha']).read_bytes().decode()

    def body(self,term):
        p=self.terms[term]['source_body_path'];return (ROOT/self.p['cache']/self.p['sources'][p]['git_blob_sha']).read_bytes().decode()

    def prose(self,term):
        cs=[r for r in self.q['source_axis_control_contexts'] if r['term_id_original']==term];return [t for t,_ in body_parts(self.body(term),cs,term)[0]]

    def test_five_terms_thirteen_new_paragraphs_fifteen_occurrences_keep_shared_conjunction_occurrences(self):
        self.assertEqual((len(self.terms),len(self.g['original-knowledge.jsonl']),len(self.g['knowledge-occurrences.jsonl'])),(5,13,15));self.assertEqual(len(self.q['exact_in_batch_prose_reuse_occurrences']),2)
        paragraphs=[self.prose(t)[-1] for t in ('xrot_axis','yrot_axis','zrot_axis')];self.assertEqual(len(set(paragraphs)),1);self.assertIn('Y-transparencies',paragraphs[0]);self.assertIn('YTUC',paragraphs[0])

    def test_three_rotation_API_texts_share_only_complete_markup_not_axes_or_direction_paragraphs(self):
        first=self.apis['xrot_axis'];self.assertIsNone(first['exact_prior_or_in_batch_API_context_markup_ref'])
        for term in ('yrot_axis','zrot_axis'):
            r=self.apis[term];ref=r['exact_prior_or_in_batch_API_context_markup_ref'];self.assertEqual(ref['record_id'],first['sample_id']);self.assertEqual(r['original_source_markup'],first['original_source_markup']);self.assertNotEqual(r['source_glossary_term_ref'],first['source_glossary_term_ref']);self.assertFalse(r['different_native_axes_or_parameter_semantics_merged'])
        self.assertIn('turn to the left',self.prose('xrot_axis')[1]);self.assertIn('turn upwards',self.prose('yrot_axis')[1]);self.assertIn('rotate to the left',self.prose('zrot_axis')[1]);self.assertTrue(self.prose('yrot_axis')[0].endswith('space. '))

    def test_negative_YEAR_range_and_all_original_API_literals_remain_distinct_from_font_example(self):
        expected={'xrot_axis':['0','-180','180','1'],'year_axis':['2000','-4000','4000','1'],'yela_axis':['0','-100','100','1'],'yrot_axis':['0','-180','180','1'],'zrot_axis':['0','-180','180','1']};self.assertEqual({k:r['source_data_values_original'] for k,r in self.apis.items()},expected);self.assertIn('starts in 1979',self.body('year_axis'));self.assertIn('progresses to 2050',self.body('year_axis'));self.assertIn('metaphorically',self.prose('year_axis')[0]);self.assertIn('1979 to 2019',self.prose('year_axis')[1]);self.assertIn('based on current forecasts',self.prose('year_axis')[1]);self.assertTrue(self.prose('year_axis')[1].endswith('to 2050. '));self.assertIn('4,000 BCE to 4,000 CE',self.prose('year_axis')[2])

    def test_Tilt_Prisim_and_Climate_Crisis_font_stay_held_without_spelling_or_URL_alias(self):
        holds=self.g['caption-literal-name-holds.jsonl'];self.assertEqual([r['source_visible_font_name_original'] for r in holds],['Tilt Prisim','Climate Crisis font','Tilt Prisim']);self.assertEqual(holds[0]['source_url_original'],'https://fonts.google.com/specimen/Tilt+Prism');self.assertEqual(len(self.g['caption-font-metadata-reference-links.jsonl']),1);self.assertEqual(set(self.p['caption_metadata_targets']),{'Wavefont'});self.assertTrue(all(r['native_family_project_URL_or_fuzzy_alias_inferred'] is False for r in holds))

    def test_Wavefont_explicit_registry_overrides_do_not_replace_YELA_education_default_or_imply_native_measurement(self):
        fs=self.original['literal_scalar_fields_original'];overrides=[r for r in fs if r['source_scope_original'] and r['source_scope_original'][0]['message_name_original']=='registry_default_overrides'];self.assertEqual([r['decoded_value_original'] for r in overrides],['ROND',100.0,'YELA',-100.0]);self.assertEqual(self.apis['yela_axis']['source_data_values_original'][0],'0');self.assertIn('zero, which center-aligns',self.prose('yela_axis')[1]);self.assertIn('-100% aligns them to the bottom',self.prose('yela_axis')[1]);self.assertIn('100% aligns them to the top',self.prose('yela_axis')[1]);self.assertFalse(self.g['caption-font-metadata-reference-links.jsonl'][0]['current_native_axis_defaults_glyph_coverage_or_visual_identity_reverified'])

    def test_seven_sample_strings_keep_Unicode_quoted_digits_and_three_distinct_poster_occurrences(self):
        parsed=literal_metadata_fields(self.metadata);sample=[r for r in parsed['literal_scalar_fields_original'] if r['source_scope_original'] and r['source_scope_original'][0]['message_name_original']=='sample_text'];self.assertEqual([r['source_field_original'] for r in sample],['masthead_full','masthead_partial','styles','tester','poster_sm','poster_md','poster_lg']);self.assertTrue(all(r['source_storage_kind']=='textproto_string' for r in sample));self.assertEqual([r['decoded_value_original'] for r in sample[-3:]],['0123456789']*3);self.assertEqual(len({r['source_value_span']['unicode_start'] for r in sample[-3:]}),3);self.assertIn('Ŝ',sample[2]['decoded_value_original']);self.assertEqual(parsed,{k:self.original[k] for k in parsed})

    def test_root_classifications_and_minisite_scripts_URL_are_original_inert_fields_not_actions(self):
        fields=self.original['literal_scalar_fields_original'];self.assertEqual([r['decoded_value_original'] for r in fields if r['source_field_original']=='classifications'],['DISPLAY','SYMBOLS']);self.assertEqual(next(r['decoded_value_original'] for r in fields if r['source_field_original']=='minisite_url'),'https://dy.github.io/wavefont/scripts/');self.assertFalse(self.original['source_urls_archives_font_filenames_or_config_paths_executed']);self.assertEqual((self.meta_report['literal_metadata_field_occurrences'],self.meta_report['original_message_blocks']),(44,10))

    def test_closed_extension_keeps_old_rejection_and_rejects_unknown_sample_fields_or_unquoted_sample_values(self):
        with self.assertRaises(ValueError):old_metadata(self.metadata)
        for changed in (self.metadata.replace('  tester:','  commands:'),self.metadata.replace('poster_sm: "0123456789"','poster_sm: 123456789')):
            with self.assertRaises(ValueError):literal_metadata_fields(changed)

    def test_full_source_body_bytes_reconstruct_once_with_holds_captions_and_shared_context_text(self):
        rows={(name,r['sample_id']):r for name,group in self.g.items() for r in group};names={r['sample_id']:t for t,r in self.terms.items()}
        for c in self.g['term-training-contexts.jsonl']:
            t=self.body(names[c['source_glossary_term_ref']['record_id']]);pieces=[]
            for b in c['source_block_refs_in_original_order']:
                rr=b['source_record_ref'];r=rows[(Path(rr['path']).name,rr['record_id'])];s=r.get('source_span',r.get('source_figure_span'));pieces.append((s['unicode_start'],t[s['unicode_start']:s['unicode_end']]))
            pieces.extend((g['source_gap_span']['unicode_start'],g['source_gap_lexeme_original']) for g in c['original_whitespace_gap_contexts']);self.assertEqual(''.join(v for _,v in sorted(pieces)).encode(),t.encode())

    def test_full_independent_audit_rejects_repaired_caption_label_or_axis_semantics_merge(self):
        real=audit.base.frozen
        for kind in ('label','axes'):
            def changed(path):
                m,g=real(path)
                if path.resolve()==(self.output/'manifest.json').resolve():
                    g=copy.deepcopy(g)
                    if kind=='label':g['caption-literal-name-holds.jsonl'][0]['source_visible_font_name_original']='Tilt Prism'
                    else:g['original-axis-control-contexts.jsonl'][0]['different_native_axes_or_parameter_semantics_merged']=True
                return m,g
            with self.subTest(kind=kind),patch.object(audit.base,'frozen',side_effect=changed):
                with self.assertRaises(AssertionError):audit.validate(self.output)


if __name__=='__main__':unittest.main()
