import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from distill_rico_annotation_metadata import digest
from google_fonts_family_language_comments import select_resolutions
from google_fonts_knowledge_source import source_ref
from google_fonts_source_profile_resolution_ancestry_v7 import verified_eight_resolution_ancestry,verify_frozen_language_payload_boundary


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(reference):
    row=next(row for row in rows(ROOT/reference['path']) if row.get('sample_id',row.get('profile_id'))==reference['record_id'])
    if digest(row)!=reference['record_sha256']:raise ValueError('Changed immutable source record')
    return row


class VariantRFNAndLiteralNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-009-plan.json').read_bytes());cls.output=ROOT/cls.plan['source_provenance_and_resolution_output'];cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for path,h in cls.expected.items():
            m,g=checked(ROOT/path,h);cls.entries.append((path,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']

    def ancestry(self,entries=None):return verified_eight_resolution_ancestry(self.entries if entries is None else entries,self.expected,self.knowledge,self.profiles)

    def test_eight_manifest_ancestry_preserves_thirty_three_edges_thirty_indexes_and_rejects_duplicates(self):
        value=self.ancestry();self.assertEqual((value['old_resolution_manifest_count'],len(value['old_resolved_mention_identities']),value['old_context_resolution_indexes']),(8,33,30))
        with self.assertRaises(ValueError):self.ancestry(entries=self.entries[:7])
        changed=copy.deepcopy(self.entries);changed[7][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.ancestry(entries=changed)
        changed=copy.deepcopy(self.entries);changed[7][2]['new_native_original_files']=1
        with self.assertRaises(ValueError):self.ancestry(entries=changed)

    def test_actual_prior_payload_refinement_sha_and_scope_are_frozen(self):
        manifest=self.entries[-1][2];path,h=verify_frozen_language_payload_boundary(manifest)
        self.assertEqual({path:h},self.plan['required_frozen_prior_payload_boundary_refinements'])
        self.assertEqual(h,hashlib.sha256((ROOT/path).read_bytes()).hexdigest())
        changed=copy.deepcopy(manifest);changed['input_fingerprint']['current_derived_payload_boundary_refinement_sha256']='0'*64
        with self.assertRaises(ValueError):verify_frozen_language_payload_boundary(changed)
        changed=copy.deepcopy(manifest);changed['source_revision']='0'*40
        with self.assertRaises(ValueError):verify_frozen_language_payload_boundary(changed)

    def test_six_complete_variant_RFN_and_two_byte_copyright_symbols_keep_original_positions(self):
        contexts=rows(self.output/'original-metadata-variant-reserved-name-contexts.jsonl');self.assertEqual(len(contexts),3)
        for context in contexts:
            original=resolve(context['original_publisher_metadata_context_ref']);source=original['source_metadata_reference'];raw=(ROOT/self.plan['cache']/source['git_blob_sha']).read_bytes();text=raw.decode()
            statements=context['original_metadata_variant_reserved_name_statements_in_original_order'];self.assertEqual(len(statements),2)
            self.assertEqual([row['exact_metadata_variant_reserved_name_statement_original'].split()[-1] for row in statements],['Roman','Italic'])
            for statement in statements:
                position=statement['source_metadata_variant_reserved_name_statement_span'];value=statement['exact_metadata_variant_reserved_name_statement_original'];self.assertEqual(text[position['unicode_start']:position['unicode_end']],value);self.assertEqual(raw[position['utf8_byte_start']:position['utf8_byte_end']],value.encode())
                symbol=statement['source_original_copyright_symbol_span'];self.assertEqual((symbol['unicode_end']-symbol['unicode_start'],symbol['utf8_byte_end']-symbol['utf8_byte_start']),(1,2));self.assertEqual(text[symbol['unicode_start']:symbol['unicode_end']],'©')
                self.assertTrue(statement['original_variant_copyright_field_occurrence']['source_field_original']['decoded_value_original'].startswith('© 2007'))
            self.assertTrue(context['notice_copyright_prefix_original'].startswith('Copyright (c) 2010'))
            self.assertIs(context['adjacent_notice_prefix_absence_used_as_RFN_waiver'],False);self.assertIs(context['variant_RFN_full_name_used_as_family_alias'],False)

    def test_three_notice_paths_one_blob_and_new_content_bytes_have_distinct_grains(self):
        sources=self.plan['sources'];self.assertEqual((len(sources),sum(row['bytes'] for row in sources)),(6,16041))
        unique={row['git_blob_sha']:row for row in sources};self.assertEqual((len(unique),sum(row['bytes'] for row in unique.values())),(4,7137))
        contexts=rows(self.output/'publisher-metadata-provenance-contexts.jsonl');notices=[row['family_specific_notice_reference'] for row in contexts]
        self.assertEqual(len({row['path'] for row in notices}),3);self.assertEqual(len({row['git_blob_sha'] for row in notices}),1)
        self.assertEqual(sum(row['notice_original_line_ending_counts']['crlf'] for row in contexts),279)
        prior=next(row for row in rows(ROOT/'catalog/distilled/font-knowledge/source-only-batch-047/family-profiles.jsonl') if row['name']=='IM Fell English SC')['family_notice_reference'];self.assertEqual(notices[0]['sha256'],prior['sha256']);self.assertNotEqual(notices[0]['path'],prior['path'])
        self.assertEqual(sum(row['bytes'] for row in unique.values() if row['sha256']!=prior['sha256']),2685)

    def test_only_English_matches_while_uppercase_FELL_names_remain_negative_literal_boundaries(self):
        candidates=self.plan['frozen_original_unresolved_reference_candidates']+self.plan['literal_name_mismatch_boundary_evidence'];items=[]
        for item in candidates:
            items.append({'unresolved':resolve(item['original_scoped_unresolved_ref']),'unresolved_ref':item['original_scoped_unresolved_ref'],'mention':resolve(item['original_source_font_mention_ref']),'mention_ref':item['original_source_font_mention_ref']})
        mf=self.plan['source_only_profile_output']+'/manifest.json';profiles=rows(ROOT/self.plan['source_only_profile_output']/'family-profiles.jsonl');descriptors=[{'row':row,'namespace':'source_only','revision':self.plan['source_revision'],'ref':source_ref(mf,'family-profiles.jsonl',row,'profile_id')} for row in profiles]
        chosen=select_resolutions(items,descriptors,[]);self.assertEqual([item['mention']['source_name_original'] for item,_ in chosen],['IM Fell English'])
        boundaries=rows(self.output/'original-literal-name-mismatch-boundaries.jsonl');self.assertEqual(len(boundaries),2)
        for row in boundaries:
            self.assertNotEqual(row['original_guide_name'],row['original_metadata_family_name']);self.assertIs(row['source_profile_resolution_reference_created'],False);self.assertIs(row['literal_family_name_normalization_or_alias_edge_created'],False);self.assertNotIn('accepted_source_only_family_profile_ref',row)

    def test_one_new_reference_all_record_refs_and_original_512_KiB_cap(self):
        links=rows(self.output/'original-unresolved-profile-resolution-overlays.jsonl');indexes=rows(self.output/'original-context-resolution-index-deltas.jsonl');self.assertEqual((len(links),len(indexes)),(1,1));self.assertEqual(links[0]['source_name_original'],'IM Fell English')
        self.assertFalse({digest(row['original_source_font_mention_ref']) for row in links}&self.ancestry()['old_resolved_mention_identities'])
        manifest=json.loads((self.output/'manifest.json').read_bytes());seen=0
        def walk(value):
            nonlocal seen
            if isinstance(value,dict):
                if set(value)=={'source_manifest','path','record_id','record_sha256'}:resolve(value);seen+=1
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        for entry in manifest['outputs']:
            for row in rows(self.output/entry['path']):walk(row)
        self.assertGreaterEqual(seen,20)
        self.assertNotIn('derived_payload_boundary_refinement',manifest);self.assertEqual(self.plan['maximum_new_payload_bytes'],524288)
        self.assertLessEqual(sum(file.stat().st_size for file in list(self.output.iterdir())+list((ROOT/self.plan['source_only_profile_output']).iterdir())),524288)
        self.assertEqual((manifest['new_native_original_files'],manifest['new_human_preference_votes'],manifest['new_original_author_prose_samples']),(0,0,0));self.assertIs(manifest['old_artifacts_rewritten'],False)


if __name__=='__main__':unittest.main()
