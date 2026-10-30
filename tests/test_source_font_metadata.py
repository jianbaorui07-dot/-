import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_source_font_metadata import link

class SourceFamilyLinkTests(unittest.TestCase):
    def reference(self,name='Open Sans--700',key='open sans',weight=700,state='unmatched'):
        return {'match_state':state,'source_font_reference':name,'normalized_family_key':key,'weight_from_source_name_suffix':weight,
                'design_id':'design-a','source':'crello','source_field':'/features/font_families/0'}

    def test_weight_suffix_is_not_promoted_to_verified_variant(self):
        result=link([{'name':'Open Sans','profile_id':'source-family'}],[self.reference()])
        self.assertEqual(result[0]['source_weight_suffix'],700)
        self.assertFalse(result[0]['native_variant_resolved'])
        self.assertFalse(result[0]['native_font_availability_rechecked'])
        self.assertFalse(result[0]['human_font_preference_label'])

    def test_punctuation_is_not_fuzzily_matched_and_existing_links_are_skipped(self):
        profiles=[{'name':'Open Sans','profile_id':'source-family'}]
        refs=[self.reference('OpenSans','opensans',None),self.reference(state='unique_exact_family_name')]
        self.assertEqual(link(profiles,refs),[])

    def test_ambiguous_family_profiles_and_changed_normalization_rejected(self):
        profiles=[{'name':'Open Sans','profile_id':'one'},{'name':'OPEN SANS','profile_id':'two'}]
        with self.assertRaises(ValueError):link(profiles,[self.reference()])
        with self.assertRaises(ValueError):link(profiles[:1],[self.reference(key='wrong')])

    def test_prior_exact_source_reference_identity_is_not_counted_again(self):
        r=self.reference();identity=(r['source'],r['design_id'],r['source_field'],r['source_font_reference'])
        self.assertEqual(link([{'name':'Open Sans','profile_id':'source'}],[r],{identity}),[])
