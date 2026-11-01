import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from google_fonts_source_profile_resolution_ancestry import verified_resolution_ancestry
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]


class ResolutionAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-003-plan.json').read_bytes());cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for mf,h in cls.expected.items():
            m,g=checked(ROOT/mf,h);cls.entries.append((mf,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']

    def check(self,entries=None,expected=None,knowledge=None,profiles=None):
        return verified_resolution_ancestry(self.entries if entries is None else entries,self.expected if expected is None else expected,self.knowledge if knowledge is None else knowledge,self.profiles if profiles is None else profiles)

    def test_both_accepted_manifests_preserve_fifteen_mentions_and_two_pair_positions(self):
        r=self.check();self.assertEqual((len(r['old_resolved_mention_identities']),len(r['old_resolved_unresolved_record_identities']),len(r['old_pairing_resolution_positions']),r['old_context_resolution_indexes']),(15,15,2,15))

    def test_missing_changed_hash_and_broken_second_to_first_ancestry_fail(self):
        with self.assertRaises(ValueError):self.check(entries=self.entries[1:])
        changed=dict(self.expected);changed[next(iter(changed))]='0'*64
        with self.assertRaises(ValueError):self.check(expected=changed)
        changed=copy.deepcopy(self.entries);changed[1][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'][next(iter(self.expected))]='0'*64
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);changed[0][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests']={}
        with self.assertRaises(ValueError):self.check(entries=changed)

    def test_source_knowledge_profile_parent_and_native_or_vote_promotions_fail(self):
        changed=dict(self.knowledge);changed[next(iter(changed))]='0'*64
        with self.assertRaises(ValueError):self.check(knowledge=changed)
        changed=dict(self.profiles);changed[self.entries[1][2]['source_only_profile_manifest']]='0'*64
        with self.assertRaises(ValueError):self.check(profiles=changed)
        for key,value in [('new_native_original_files',1),('new_human_preference_votes',True),('raw_material_counters_advanced',True),('model_training','trained')]:
            changed=copy.deepcopy(self.entries);changed[1][2][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):self.check(entries=changed)

    def test_duplicate_original_resolution_and_record_ids_cannot_be_counted_again(self):
        changed=copy.deepcopy(self.entries);changed[1][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['sample_id']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['sample_id']
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);target=changed[1][3]['original-unresolved-profile-resolution-overlays.jsonl'][0];old=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0];target['original_source_font_mention_ref']=old['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.check(entries=changed)
        changed=copy.deepcopy(self.entries);pairs=changed[1][3]['original-pairing-unresolved-profile-resolution-overlays.jsonl'];pairs[0]['source_name_position_original']=True
        with self.assertRaises(ValueError):self.check(entries=changed)

    def test_actual_three_new_resolutions_exclude_all_fifteen_frozen_ids(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];links=rows(new/'original-unresolved-profile-resolution-overlays.jsonl');new_ids={digest(r['original_source_font_mention_ref']) for r in links};self.assertEqual(len(new_ids),3);self.assertFalse(new_ids&self.check()['old_resolved_mention_identities']);self.assertEqual({r['source_name_original'] for r in links},{'Cabin','Scope One','Source Serif 4'})
        self.assertFalse((new/'original-pairing-unresolved-profile-resolution-overlays.jsonl').exists())

    def test_actual_unicode_metadata_reserved_name_spans_absence_and_all_refs(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];contexts=rows(new/'publisher-metadata-provenance-contexts.jsonl');source=next(r for r in contexts if r['source_family_name_original']=='Source Serif 4');fields=source['literal_scalar_fields_original'];copyrights=[f for f in fields if f['source_field_original']=='copyright'];self.assertEqual(len(copyrights),2);self.assertTrue(all('© 2014 - 2021' in f['decoded_value_original'] and f['decoded_value_original'].endswith('with Reserved Font Name ‘Source’.') for f in copyrights));self.assertNotIn('Reserved Font Name',source['notice_copyright_prefix_original']);self.assertEqual(next(f['decoded_value_original'] for f in fields if f['source_field_original']=='designer'),'Frank Grießhammer')
        for context in contexts:
            self.assertFalse(any(f['source_field_original'] in ('archive_url','config_yaml') for f in context['literal_scalar_fields_original']));self.assertFalse(any(block['source_scope_original'][0]['message_name_original']=='registry_default_overrides' for block in context['message_blocks_original']))
        cache=ROOT/self.plan['cache'];raw=(cache/source['source_metadata_reference']['git_blob_sha']).read_bytes()
        for field in copyrights:
            sp=field['source_value_span'];lexeme=raw[sp['utf8_byte_start']:sp['utf8_byte_end']];self.assertEqual(lexeme.decode(),field['source_lexeme_original']);self.assertEqual(hashlib.sha256(lexeme).hexdigest(),sp['exact_source_sha256'])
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
