import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from google_fonts_family_notice_plural import literal_metadata_fields,complete_copyright_prefix
from google_fonts_family_metadata_classification import complete_copyright_prefix as previous_prefix
from google_fonts_source_profile_resolution_ancestry_v4 import verified_five_resolution_ancestry
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(rr):
    row=next(r for r in rows(ROOT/rr['path']) if r.get('sample_id',r.get('profile_id'))==rr['record_id'])
    if digest(row)!=rr['record_sha256']:raise ValueError('Changed immutable source record')
    return row


class PluralRepeatedSourceTests(unittest.TestCase):
    def test_complete_plural_prefix_and_mixed_quote_pair_remain_original(self):
        text='Copyright Project,\nwith Reserved Font Names "Example"\n\nOFL grant\n';p=complete_copyright_prefix(text);self.assertEqual(p['notice_copyright_prefix_original'],'Copyright Project,\nwith Reserved Font Names "Example"');self.assertEqual(len(p['notice_copyright_prefix_original'].splitlines()),2)
        with self.assertRaises(ValueError):previous_prefix(text)
        text='Copyright Project, with Reserved Font Name "Encode Sans”.\r\n\r\nOFL grant\r\n';p=complete_copyright_prefix(text);self.assertTrue(p['notice_copyright_prefix_original'].endswith('"Encode Sans”.'));self.assertEqual(p['notice_original_line_ending_counts'],{'crlf':3,'bare_lf':0,'bare_cr':0})
        with self.assertRaises(ValueError):complete_copyright_prefix('Copyright Project,\nwith Reserved Font NameX "Example"\n\nOFL grant')

    def test_repeated_classifications_keep_distinct_ordinal_values_and_script(self):
        text='name: "Sriracha"\ncategory: "HANDWRITING"\nprimary_script: "Thai"\nclassifications: "DISPLAY"\nclassifications: "HANDWRITING"\nsubsets: "thai"\n';fields=literal_metadata_fields(text)['literal_scalar_fields_original'];classes=[r for r in fields if r['source_field_original']=='classifications'];self.assertEqual([(r['source_field_occurrence_ordinal'],r['decoded_value_original']) for r in classes],[(0,'DISPLAY'),(1,'HANDWRITING')]);self.assertEqual(next(r['decoded_value_original'] for r in fields if r['source_field_original']=='primary_script'),'Thai');self.assertEqual(fields[1]['decoded_value_original'],'HANDWRITING')


class FiveResolutionAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-006-plan.json').read_bytes());cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for mf,h in cls.expected.items():
            m,g=checked(ROOT/mf,h);cls.entries.append((mf,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']

    def check(self,entries=None,expected=None):return verified_five_resolution_ancestry(self.entries if entries is None else entries,self.expected if expected is None else expected,self.knowledge,self.profiles)

    def test_five_manifest_ancestry_separates_twenty_four_edges_from_twenty_two_indexes(self):
        r=self.check();self.assertEqual((r['old_resolution_manifest_count'],len(r['old_resolved_mention_identities']),r['old_context_resolution_indexes']),(5,24,22))
        with self.assertRaises(ValueError):self.check(entries=self.entries[:4])
        changed=copy.deepcopy(self.entries);changed[4][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'].pop(next(iter(self.expected)))
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=dict(self.expected);changed[next(reversed(changed))]='0'*64
        with self.assertRaises(ValueError):self.check(expected=changed)

    def test_shared_context_cannot_be_expanded_or_old_resolution_promoted(self):
        changed=copy.deepcopy(self.entries);parts=changed[4][3];parts['original-context-resolution-index-deltas.jsonl']*=3
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[4][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[4][2]['new_native_original_files']=1
        with self.assertRaises(ValueError):self.check(entries=changed)

    def test_current_three_refs_and_three_indexes_are_new_only_in_declared_scope(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];links=rows(new/'original-unresolved-profile-resolution-overlays.jsonl');indexes=rows(new/'original-context-resolution-index-deltas.jsonl');self.assertEqual((len(links),len(indexes)),(3,3));old=self.check();ids={digest(r['original_source_font_mention_ref']) for r in links};self.assertFalse(ids&old['old_resolved_mention_identities']);self.assertEqual((len(ids|old['old_resolved_mention_identities']),old['old_context_resolution_indexes']+len(indexes)),(27,25));self.assertEqual({r['source_name_original'] for r in links},{'Sriracha','Creepster','Encode Sans'})

    def test_actual_repeated_fields_mixed_quote_widths_variant_ranges_and_all_refs(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];classification=rows(new/'original-literal-classification-contexts.jsonl')[0];self.assertEqual([(r['source_field_original']['source_field_original'],r['source_field_original']['source_field_occurrence_ordinal'],r['source_field_original']['decoded_value_original']) for r in classification['original_extended_classification_field_occurrences']],[('primary_script',0,'Thai'),('classifications',0,'DISPLAY'),('classifications',1,'HANDWRITING')]);self.assertIs(classification['repeated_fields_collapsed_category_replaced_or_glyph_coverage_visual_style_inferred'],False)
        prefix=next(r for r in rows(new/'complete-inline-reserved-name-prefix-contexts.jsonl') if r['source_family_name_original']=='Creepster');self.assertEqual(len(prefix['notice_copyright_prefix_original'].splitlines()),2);self.assertEqual(prefix['reserved_name_label_original'],'Reserved Font Names')
        quote=rows(new/'original-C-and-mixed-notice-quote-contexts.jsonl')[0];self.assertEqual(quote['notice_RFN_quote_pair_original'],{'opening':'"','closing':'”'});opening=quote['source_notice_opening_quote_span'];closing=quote['source_notice_closing_quote_span'];self.assertEqual((opening['utf8_byte_end']-opening['utf8_byte_start'],closing['utf8_byte_end']-closing['utf8_byte_start'],closing['unicode_end']-closing['unicode_start']),(1,3,1));self.assertEqual(len(quote['source_C_escaped_apostrophe_occurrence_spans_in_original_metadata_lexeme']),2)
        profile=next(r for r in rows(ROOT/self.plan['source_only_profile_output']/'family-profiles.jsonl') if r['name']=='Encode Sans');self.assertEqual((profile['font_variants'][0]['weight'],profile['font_variants'][0]['full_name']),(400,'Encode Sans Condensed Thin'));self.assertEqual(profile['axes'],[{'tag':'wdth','min_value':75.0,'max_value':125.0},{'tag':'wght','min_value':100.0,'max_value':900.0}])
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
