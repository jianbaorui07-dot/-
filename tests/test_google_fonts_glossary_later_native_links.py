"""Later-source boundary, repeated exact references and mutation rejection."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from google_fonts_glossary_native_links import paragraph_links, exact_native_target
from validate_google_fonts_glossary_native_links import source_links
from distill_uswds_type_spacing import span
import validate_google_fonts_glossary_later_native_links as audit


class LaterNativeReferences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=ROOT/'catalog/distilled/google-fonts-knowledge/glossary-later-native-links-001';cls.m=json.loads((cls.output/'manifest.json').read_bytes());cls.p=json.loads((ROOT/cls.m['plan']).read_bytes());cls.g={x['path']:[json.loads(l) for l in (cls.output/x['path']).read_text().splitlines()] for x in cls.m['outputs']};cls.links=cls.g['source-native-link-occurrences.jsonl'];cls.pairs=cls.g['resolved-term-pair-index.jsonl']

    def resolve(self,rr):
        rows=map(json.loads,(ROOT/rr['path']).read_text().splitlines());row=next(r for r in rows if r['sample_id']==rr['record_id']);canonical=json.dumps(row,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode();self.assertEqual(hashlib.sha256(canonical).hexdigest(),rr['record_sha256']);return row

    def test_eight_later_source_terms_are_disjoint_from_old_twenty_and_127_link_scope(self):
        self.assertEqual(self.m['source_native_term_ids_original'],['serif','sans_serif','slab_serif_egyptian_clarendon','monospaced','body','display','text_copy','type']);self.assertFalse(set(self.m['source_native_term_ids_original'])&set(self.p['excluded_original_base_source_term_ids']));self.assertEqual(len(self.p['excluded_original_base_source_term_ids']),20)
        base=ROOT/self.p['frozen_native_link_association_manifest'];self.assertEqual(hashlib.sha256(base.read_bytes()).hexdigest(),self.p['frozen_native_link_association_manifest_sha256']);original=[json.loads(l) for l in (base.parent/'source-native-link-occurrences.jsonl').read_text().splitlines()];self.assertEqual((len(original),sum(r['target_existing_glossary_term_ref'] is None for r in original)),(127,72))

    def test_49_link_occurrences_48_pairs_resolve_to_185_registry_without_new_definitions_votes_or_assets(self):
        self.assertEqual((len(self.links),len(self.pairs)),(49,48));self.assertEqual(self.m['counts']['frozen_target_native_term_records'],185);self.assertEqual(self.m['counts']['selected_complete_original_paragraph_occurrences'],27);self.assertTrue(all(r['target_state']=='exact_same_revision_canonical_native_id' for r in self.links));self.assertNotIn('unresolved-native-term-id-index.jsonl',self.g)
        self.assertEqual([self.m[k] for k in ('new_source_download_bytes','new_native_original_files','new_original_knowledge_samples_or_occurrences','new_real_human_preference_votes')],[0]*4)

    def test_repeated_Text_Copy_to_Type_keeps_two_source_occurrences_and_two_distinct_link_spans(self):
        pair=next(r for r in self.pairs if r['source_native_term_id_original']=='text_copy' and r['target_native_term_id_original']=='type');self.assertEqual(pair['source_occurrence_count'],2);refs=pair['source_link_occurrence_refs_in_original_order'];self.assertEqual(len({r['record_id'] for r in refs}),2);rows=[self.resolve(r) for r in refs];self.assertEqual(len({r['source_link_span']['unicode_start'] for r in rows}),2);self.assertEqual({r['source_link_native_term_id_original'] for r in rows},{'type'})

    def test_every_source_link_keeps_original_markup_label_URL_native_ID_and_absolute_UTF8_spans(self):
        for r in self.links:
            term=self.resolve(r['source_glossary_term_ref']);source=term['source_body_path'];receipt=self.p['source_small_text_receipts'][source];body=(ROOT/receipt['cache']/receipt['git_blob_sha']).read_bytes().decode();occ=self.resolve(r['source_original_paragraph_occurrence_ref']);prose=self.resolve(r['source_original_knowledge_ref'])['decoded_source_text_original'];all_links=source_links(prose,body,occ['source_span']);matching=[v for v in all_links if v['source_link_span']==r['source_link_span']];self.assertEqual(len(matching),1)
            for key,value in matching[0].items():self.assertEqual(r[key],value)
            target=self.resolve(r['target_existing_glossary_term_ref']);self.assertEqual(target['term_id_original'],r['source_link_native_term_id_original']);self.assertFalse(r['native_id_normalized_URL_decoded_or_metadata_alias_redirected']);self.assertFalse(r['source_reference_promoted_to_new_definition_native_asset_or_human_preference'])

    def test_exact_ID_lookup_does_not_apply_metadata_alias_casefold_URL_decoding_or_space_repair(self):
        registry={'sans_serif':{'literal':'known'}};self.assertEqual(exact_native_target('sans_serif',registry),{'literal':'known'})
        for value in ('Sans_Serif','sans%5fserif','sans serif','sans-serif','sans_serif?x=1'):self.assertIsNone(exact_native_target(value,registry))

    def test_native_source_parsers_reject_unreviewed_case_query_fragment_or_nested_label_shapes(self):
        for original in ('[term](/glossary/Serif)','[term](/glossary/serif?x=1)','[term](/glossary/serif#x)','[[term]](/glossary/serif)'):
            for parser in (paragraph_links,source_links):
                with self.subTest(original=original,parser=parser.__module__):
                    with self.assertRaises((AssertionError,ValueError)):parser(original,original,span(original,0,len(original)))

    def test_no_source_download_is_needed_and_accepted_body_hashes_and_old_paragraph_samples_stay_frozen(self):
        self.assertEqual((self.p['maximum_new_download_bytes'],self.p['source_small_text_members_reused_without_download'],self.p['source_small_text_bytes_reused_without_download']),(0,8,9656));self.assertEqual(len(self.m['input_fingerprint']['frozen_original_glossary_manifests']),31);self.assertEqual(len(self.m['input_fingerprint']['frozen_original_guide_knowledge_manifests']),26)
        for path,value in self.m['input_fingerprint']['frozen_original_glossary_manifests'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),value)

    def test_full_independent_audit_rejects_lost_repeat_reference_label_repair_or_alias_promotion(self):
        real=audit.frozen
        for kind in ('repeat','label','alias'):
            def changed(path):
                m,g=real(path)
                if path.resolve()==(self.output/'manifest.json').resolve():
                    g=copy.deepcopy(g)
                    if kind=='repeat':
                        r=next(r for r in g['resolved-term-pair-index.jsonl'] if r['source_occurrence_count']==2);r['source_link_occurrence_refs_in_original_order']=r['source_link_occurrence_refs_in_original_order'][:1];r['source_occurrence_count']=1
                    elif kind=='label':g['source-native-link-occurrences.jsonl'][0]['source_link_label_original']='Normalized Label'
                    else:g['source-native-link-occurrences.jsonl'][0]['native_id_normalized_URL_decoded_or_metadata_alias_redirected']=True
                return m,g
            with self.subTest(kind=kind),patch.object(audit,'frozen',side_effect=changed):
                with self.assertRaises(AssertionError):audit.validate(self.output)


if __name__=='__main__':unittest.main()
