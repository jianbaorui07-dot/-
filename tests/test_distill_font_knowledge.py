import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_font_knowledge import family_name, link_fonts, parse_profile


class FontKnowledgeTests(unittest.TestCase):
    def fixture(self):
        text='''name: "Source Font"
designer: "Source Designer"
license: "OFL"
category: "SANS_SERIF"
fonts { name: "Source Font" style: "normal" weight: 400 filename: "Source-Regular.ttf" }
subsets: "latin"
axes { tag: "wght" min_value: 100 max_value: 900 }
'''
        metadata={'source_path':'ofl/sourcefont/METADATA.pb','sha256':'a'*64,'role':'annotation'}
        assets={'ofl/sourcefont/Source-Regular.ttf':{'source_path':'ofl/sourcefont/Source-Regular.ttf','role':'native','sha256':'b'*64},
                'ofl/sourcefont/OFL.txt':{'source_path':'ofl/sourcefont/OFL.txt','role':'annotation','sha256':'c'*64}}
        return text.encode(),metadata,assets

    def test_publisher_fields_axes_and_materials_are_preserved(self):
        text,meta,assets=self.fixture();p=parse_profile(text,meta,assets)
        self.assertEqual(p['name'],'Source Font');self.assertEqual(p['designer'],'Source Designer')
        self.assertEqual(p['font_variants'][0]['weight'],400)
        self.assertEqual(p['axes'],[{'tag':'wght','min_value':100.0,'max_value':900.0}])
        self.assertTrue(p['font_variants'][0]['available_in_verified_corpus'])
        self.assertTrue(p['license_notice_present_in_current_corpus'])
        self.assertFalse(p['glyph_coverage_independently_checked'])

    def test_declared_license_is_distinct_from_missing_notice_or_binary(self):
        text,meta,assets=self.fixture();p=parse_profile(text,meta,{})
        self.assertEqual(p['license'],'OFL')
        self.assertFalse(p['license_notice_present_in_current_corpus'])
        self.assertFalse(p['font_variants'][0]['available_in_verified_corpus'])
        self.assertIsNone(p['font_variants'][0]['material'])

    def test_missing_optional_style_and_weight_are_not_filled_with_defaults(self):
        text,meta,assets=self.fixture()
        p=parse_profile(text.replace(b'style: "normal" weight: 400 ',b''),meta,assets)
        self.assertNotIn('style',p['font_variants'][0])
        self.assertNotIn('weight',p['font_variants'][0])

    def test_exact_family_matching_does_not_choose_variant_or_fuzzy_name(self):
        text,meta,assets=self.fixture();p=parse_profile(text,meta,assets)
        designs={'lica':[{'design_id':'one','features':{'font_families':['SOURCE   FONT--700','Source-Font','Unknown']}}]}
        links=link_fonts([p],designs)
        self.assertEqual([r['match_state'] for r in links],['unique_exact_family_name','unmatched','unmatched'])
        self.assertEqual(links[0]['weight_from_source_name_suffix'],700)
        self.assertNotIn('chosen_variant',links[0])

    def test_duplicate_exact_names_remain_ambiguous(self):
        profiles=[{'name':'Same Font','profile_id':'one'},{'name':'same font','profile_id':'two'}]
        row=link_fonts(profiles,{'crello':[{'design_id':'one','features':{'font_families':['Same Font']}}]})[0]
        self.assertEqual(row['match_state'],'ambiguous_exact_family_name')
        self.assertEqual(row['matching_family_profile_ids'],['one','two'])

    def test_unicode_and_numeric_suffix_normalization_retains_other_punctuation(self):
        self.assertEqual(family_name('Cafe\u0301--400'),('café',400))
        self.assertEqual(family_name('Source-Font--italic'),('source-font--italic',None))


if __name__=='__main__':unittest.main()
