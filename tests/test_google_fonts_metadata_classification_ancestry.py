import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from google_fonts_family_metadata_classification import literal_metadata_fields,complete_copyright_prefix
from google_fonts_family_metadata_provenance_extended import literal_metadata_fields as previous_fields,complete_copyright_prefix as previous_prefix
from google_fonts_source_profile_resolution_ancestry_v2 import verified_three_resolution_ancestry
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]


class LiteralClassificationTests(unittest.TestCase):
    def test_new_top_level_fields_are_literal_distinct_and_old_parser_stays_closed(self):
        text='name: "Lobster"\ncategory: "DISPLAY"\nstroke: "SANS_SERIF"\nclassifications: "DISPLAY"\nprimary_script: "Latn"\nsubsets: "cyrillic"\n'
        parsed=literal_metadata_fields(text);fields=parsed['literal_scalar_fields_original'];self.assertEqual([f['decoded_value_original'] for f in fields],['Lobster','DISPLAY','SANS_SERIF','DISPLAY','Latn','cyrillic']);self.assertEqual([f['source_field_original'] for f in fields],['name','category','stroke','classifications','primary_script','subsets'])
        with self.assertRaises(ValueError):previous_fields(text)
        for text in ['source {\n stroke: "SERIF"\n}\n','classifications: 1\n','execute: "anything"\n']:
            with self.subTest(text=text),self.assertRaises(ValueError):literal_metadata_fields(text)

    def test_complete_inline_straight_and_curly_quote_rfn_prefixes_are_not_truncated(self):
        for phrase in ['with Reserved Font Name "Lobster".','with Reserved Font Name “RevReading Lexend”.']:
            prefix='Copyright 2018 Project, '+phrase;text=prefix+'\n\nThis Font Software is licensed\n';parsed=complete_copyright_prefix(text);self.assertEqual(parsed['notice_copyright_prefix_original'],prefix);sp=parsed['notice_copyright_prefix_span'];self.assertEqual(text.encode()[:sp['utf8_byte_end']],prefix.encode());self.assertEqual(hashlib.sha256(prefix.encode()).hexdigest(),sp['exact_source_sha256'])
            with self.assertRaises(ValueError):previous_prefix(text)
        text='Copyright A\nCopyright B\nwith Reserved Font Name Example.\n\nLicense\n';self.assertEqual(len(complete_copyright_prefix(text)['notice_copyright_prefix_original'].splitlines()),3)
        with self.assertRaises(ValueError):complete_copyright_prefix('Copyright A\nnot a reviewed copyright line\n\nLicense')


class ThreeResolutionAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-004-plan.json').read_bytes());cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for mf,h in cls.expected.items():
            m,g=checked(ROOT/mf,h);cls.entries.append((mf,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']

    def check(self,entries=None,expected=None):return verified_three_resolution_ancestry(self.entries if entries is None else entries,self.expected if expected is None else expected,self.knowledge,self.profiles)

    def test_three_manifests_and_eighteen_exact_resolution_identities_are_required(self):
        r=self.check();self.assertEqual((r['old_resolution_manifest_count'],len(r['old_resolved_mention_identities']),r['old_context_resolution_indexes'],len(r['old_pairing_resolution_positions'])),(3,18,18,2))
        with self.assertRaises(ValueError):self.check(entries=self.entries[:2])
        changed=dict(self.expected);changed[next(reversed(changed))]='0'*64
        with self.assertRaises(ValueError):self.check(expected=changed)
        changed=copy.deepcopy(self.entries);changed[2][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'].pop(next(iter(self.expected)))
        with self.assertRaises(ValueError):self.check(entries=changed)

    def test_third_duplicate_originals_empty_pairing_artifacts_and_native_promotions_fail(self):
        changed=copy.deepcopy(self.entries);changed[2][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[2][3]['original-pairing-unresolved-profile-resolution-overlays.jsonl']=[]
        with self.assertRaises(ValueError):self.check(entries=changed)
        for field,value in [('new_native_original_files',1),('new_author_pairing_profile_reference_edges',True),('model_training','trained')]:
            changed=copy.deepcopy(self.entries);changed[2][2][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):self.check(entries=changed)

    def test_new_three_mentions_exclude_prior_eighteen_without_rewriting_guide_labels(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];links=rows(new/'original-unresolved-profile-resolution-overlays.jsonl');ids={digest(r['original_source_font_mention_ref']) for r in links};self.assertEqual(len(ids),3);self.assertFalse(ids&self.check()['old_resolved_mention_identities']);self.assertEqual({r['source_name_original'] for r in links},{'Lobster','Spectral','Lexend'});self.assertNotIn('RevReading Lexend',{r['source_name_original'] for r in links})

    def test_actual_classification_rfn_map_case_and_all_source_record_hashes(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];contexts=rows(new/'original-literal-classification-contexts.jsonl');self.assertEqual({r['source_family_name_original'] for r in contexts},{'Lobster','Spectral'})
        extra={r['source_family_name_original']:{f['source_field_original']['source_field_original']:f['source_field_original']['decoded_value_original'] for f in r['original_extended_classification_field_occurrences']} for r in contexts};self.assertEqual(extra,{'Lobster':{'stroke':'SANS_SERIF','classifications':'DISPLAY'},'Spectral':{'primary_script':'Latn','stroke':'SERIF'}})
        spectral=next(r for r in contexts if r['source_family_name_original']=='Spectral');self.assertIn('cyrillic',[f['source_field_original']['decoded_value_original'] for f in spectral['separate_original_category_and_declared_subset_field_occurrences']]);self.assertIs(spectral['declared_classification_values_normalized_or_native_glyph_coverage_visual_style_inferred'],False)
        rfn=rows(new/'complete-inline-reserved-name-prefix-contexts.jsonl');self.assertEqual(len(rfn),2);self.assertEqual({r['source_family_name_original']:r['same_literal_reserved_name_statement_present_in_variant_metadata'] for r in rfn},{'Lobster':True,'Lexend':False})
        case=rows(new/'upstream-adjacent-notice-case-contexts.jsonl')[0];self.assertEqual([f['source_field_original']['decoded_value_original'] for f in case['original_upstream_notice_file_mapping_fields']],['ofl.txt','ofl.txt']);self.assertEqual(case['selected_adjacent_family_notice_reference']['path'],'ofl/spectral/OFL.txt');self.assertIs(case['upstream_map_proven_as_selected_adjacent_notice_file'],False)
        manifest=json.loads((new/'manifest.json').read_bytes());seen=0
        def walk(value):
            nonlocal seen
            if isinstance(value,dict):
                if set(value)=={'source_manifest','path','record_id','record_sha256'}:
                    row=next(r for r in rows(ROOT/value['path']) if r.get('sample_id',r.get('profile_id'))==value['record_id']);self.assertEqual(digest(row),value['record_sha256']);seen+=1
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        for entry in manifest['outputs']:
            for row in rows(new/entry['path']):walk(row)
        self.assertGreater(seen,25)


if __name__=='__main__':unittest.main()
