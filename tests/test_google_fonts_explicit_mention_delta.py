import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from google_fonts_explicit_mention_delta import new_context_manifests,literal_label_boundary,label_candidates,claim_new_mention


class NewOriginalMentionDeltaGuards(unittest.TestCase):
    def test_old_manifest_scope_is_excluded_by_exact_hash_and_cannot_be_replaced(self):
        old={'catalog/old/manifest.json':'a'*64};parents={**old,'catalog/new/manifest.json':'b'*64};self.assertEqual(new_context_manifests(parents,old),{'catalog/new/manifest.json'})
        with self.assertRaises(ValueError):new_context_manifests({**parents,'catalog/old/manifest.json':'c'*64},old)
        with self.assertRaises(ValueError):new_context_manifests({'catalog/new/manifest.json':'b'*64},old)
        with self.assertRaises(ValueError):new_context_manifests(old,old)

    def test_url_shaped_display_label_is_not_decoded_or_forced_into_a_family(self):
        label='fonts.google.com/specimen/EB+Garamond';profiles={'EB Garamond':[{'namespace':'formal','source_revision':'fixed'}],label:[{'namespace':'formal','source_revision':'fixed'}]}
        self.assertTrue(literal_label_boundary(label)['source_display_label_is_url_shaped']);self.assertFalse(literal_label_boundary(label)['font_family_name_inferred_from_source_url_path']);self.assertEqual(label_candidates(label,profiles,'fixed'),[]);self.assertEqual(len(label_candidates('EB Garamond',profiles,'fixed')),1)

    def test_plain_labels_stay_exact_by_case_revision_and_namespace_ambiguity_fails(self):
        profiles={'Original':[{'namespace':'formal','source_revision':'fixed'},{'namespace':'source_only','source_revision':'older'}]};self.assertEqual(len(label_candidates('Original',profiles,'fixed')),1);self.assertEqual(label_candidates('original',profiles,'fixed'),[])
        profiles['Original'].append({'namespace':'formal','source_revision':'fixed'})
        with self.assertRaises(ValueError):label_candidates('Original',profiles,'fixed')

    def test_old_or_duplicate_occurrence_is_rejected_but_another_source_occurrence_is_new(self):
        seen=set();old={'gf-knowledge-explicit-family-mention-'+'a'*24}
        with self.assertRaises(ValueError):claim_new_mention('a'*64,seen,old)
        one=claim_new_mention('b'*64,seen,old);two=claim_new_mention('c'*64,seen,old);self.assertNotEqual(one,two)
        with self.assertRaises(ValueError):claim_new_mention('b'*64,seen,old)


if __name__=='__main__':unittest.main()
