import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from google_fonts_family_metadata_C_strings import literal_metadata_fields
from google_fonts_family_metadata_classification import literal_metadata_fields as previous_fields
from google_fonts_source_profile_resolution_ancestry_v3 import verified_four_resolution_ancestry
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(rr):
    row=next(r for r in rows(ROOT/rr['path']) if r.get('sample_id',r.get('profile_id'))==rr['record_id'])
    if digest(row)!=rr['record_sha256']:raise ValueError('Changed immutable actual source reference')
    return row


class LiteralCStringTests(unittest.TestCase):
    def test_valid_C_apostrophes_preserve_raw_lexeme_decoded_value_and_utf8_spans(self):
        escaped=chr(92)+chr(39);text='name: "É"\nfonts {\n copyright: "© Project '+escaped+'Carrois'+escaped+'"\n}\n';parsed=literal_metadata_fields(text);field=parsed['literal_scalar_fields_original'][1]
        self.assertEqual(field['decoded_value_original'],"© Project 'Carrois'");self.assertEqual(field['source_lexeme_original'].count(escaped),2);sp=field['source_value_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']],field['source_lexeme_original'].encode());self.assertEqual(hashlib.sha256(field['source_lexeme_original'].encode()).hexdigest(),sp['exact_source_sha256'])
        with self.assertRaises(ValueError):previous_fields(text)

    def test_C_hex_octal_and_escaped_double_quotes_remain_literal_not_executable(self):
        text=r'name: "\x41\101"'+'\n'+r'designer: "A \"quoted\" designer"'+'\n';fields=literal_metadata_fields(text)['literal_scalar_fields_original'];self.assertEqual([f['decoded_value_original'] for f in fields],['AA','A "quoted" designer']);self.assertEqual(fields[0]['source_lexeme_original'],r'"\x41\101"')
        for text in [r'name: "bad\z"'+'\n','exec: "anything"\n','fonts {\n weight: "400"\n}\n','source {\n commit: "x"\n']:
            with self.subTest(text=text),self.assertRaises(ValueError):literal_metadata_fields(text)


class SharedContextAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-005-plan.json').read_bytes());cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for mf,h in cls.expected.items():
            m,g=checked(ROOT/mf,h);cls.entries.append((mf,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']

    def check(self,entries=None,expected=None):return verified_four_resolution_ancestry(self.entries if entries is None else entries,self.expected if expected is None else expected,self.knowledge,self.profiles)

    def test_four_manifests_twenty_one_old_ids_and_complete_fourth_ancestry(self):
        result=self.check();self.assertEqual((result['old_resolution_manifest_count'],len(result['old_resolved_mention_identities']),result['old_context_resolution_indexes']),(4,21,21))
        with self.assertRaises(ValueError):self.check(entries=self.entries[:3])
        changed=copy.deepcopy(self.entries);changed[3][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'].pop(next(iter(self.expected)))
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=dict(self.expected);changed[next(reversed(changed))]='0'*64
        with self.assertRaises(ValueError):self.check(expected=changed)

    def test_fourth_duplicate_old_mention_native_promotion_and_empty_pairing_parts_fail(self):
        changed=copy.deepcopy(self.entries);changed[3][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[3][2]['new_native_original_files']=True
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[3][3]['original-pairing-unresolved-profile-resolution-overlays.jsonl']=[]
        with self.assertRaises(ValueError):self.check(entries=changed)

    def test_three_new_mentions_are_one_ordered_shared_context_not_three_samples(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];links=rows(new/'original-unresolved-profile-resolution-overlays.jsonl');indexes=rows(new/'original-context-resolution-index-deltas.jsonl');self.assertEqual((len(links),len(indexes)),(3,1));self.assertEqual(len({digest(r['original_source_context_ref']) for r in links}),1);self.assertEqual(len(indexes[0]['new_original_unresolved_resolution_refs_in_original_order']),3)
        ordered=[resolve(rr) for rr in indexes[0]['new_original_unresolved_resolution_refs_in_original_order']];self.assertEqual([r['source_name_original'] for r in ordered],['Carrois Gothic SC','Cormorant SC','Patrick Hand SC']);starts=[resolve(r['original_source_font_mention_ref'])['source_name_span']['unicode_start'] for r in ordered];self.assertEqual(starts,sorted(starts))
        new_ids={digest(r['original_source_font_mention_ref']) for r in links};old=self.check();self.assertFalse(new_ids&old['old_resolved_mention_identities']);self.assertEqual((len(new_ids|old['old_resolved_mention_identities']),old['old_context_resolution_indexes']+len(indexes)),(24,22))

    def test_actual_C_lexeme_message_order_CRLF_case_classification_and_all_refs(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];context=rows(new/'valid-C-escaped-apostrophe-provenance-contexts.jsonl')[0];self.assertEqual(len(context['source_C_escaped_apostrophe_occurrence_spans_in_original_lexeme']),2);self.assertEqual(context['source_message_to_font_message_gap_original'],'\n\n');self.assertLess(context['original_source_message_block']['source_block_span']['unicode_start'],context['original_font_message_block']['source_block_span']['unicode_start']);self.assertIs(context['decoded_copyright_equals_complete_adjacent_notice_prefix'],True)
        copyright_field=context['original_copyright_field_occurrence']['source_field_original'];self.assertIn(chr(92)+chr(39),copyright_field['source_lexeme_original']);self.assertIn("'Carrois'",copyright_field['decoded_value_original'])
        rfn=rows(new/'complete-inline-reserved-name-prefix-contexts.jsonl')[0];self.assertEqual(rfn['exact_inline_reserved_name_statement_original'],"with Reserved Font Name 'Carrois'");self.assertEqual(rfn['notice_original_line_ending_counts'],{'crlf':93,'bare_lf':0,'bare_cr':0})
        note=rows(new/'copyright-wording-source-contexts.jsonl')[0];self.assertEqual(len(note['original_variant_copyright_field_occurrences']),5);self.assertTrue(note['notice_copyright_prefix_original'].startswith('Copyright 2015 the Cormorant'));self.assertTrue(all(f['source_field_original']['decoded_value_original'].startswith('Copyright 2015 The Cormorant') for f in note['original_variant_copyright_field_occurrences']))
        classification=rows(new/'original-literal-classification-contexts.jsonl')[0];self.assertEqual(classification['source_family_name_original'],'Patrick Hand SC');self.assertEqual({f['source_field_original']['source_field_original']:f['source_field_original']['decoded_value_original'] for f in classification['original_extended_classification_field_occurrences']},{'stroke':'SANS_SERIF','classifications':'HANDWRITING'})
        manifest=json.loads((new/'manifest.json').read_bytes());seen=0
        def walk(value):
            nonlocal seen
            if isinstance(value,dict):
                if set(value)=={'source_manifest','path','record_id','record_sha256'}:resolve(value);seen+=1
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        for entry in manifest['outputs']:
            for row in rows(new/entry['path']):walk(row)
        self.assertGreater(seen,25)


if __name__=='__main__':unittest.main()
