import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from google_fonts_family_metadata_provenance_extended import literal_metadata_fields,complete_copyright_prefix,select_pairing_resolutions
from google_fonts_knowledge_source import source_ref
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(rr):
    row=next(r for r in rows(ROOT/rr['path']) if r.get('sample_id',r.get('profile_id'))==rr['record_id'])
    if digest(row)!=rr['record_sha256']:raise ValueError('Changed immutable actual source record')
    return row


class ExtendedProvenanceTests(unittest.TestCase):
    def test_archive_and_config_values_are_literal_scoped_data_only(self):
        text='name: "É"\r\nsource {\r\n archive_url: "https://example.test/$(never-run).zip"\r\n config_yaml: "sources/config.yaml"\r\n}\r\n'
        fields=literal_metadata_fields(text)['literal_scalar_fields_original'];self.assertEqual([f['source_field_original'] for f in fields],['name','archive_url','config_yaml']);self.assertEqual(fields[1]['decoded_value_original'],'https://example.test/$(never-run).zip')
        for field in fields:
            sp=field['source_value_span'];self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']],field['source_lexeme_original'].encode());self.assertEqual(hashlib.sha256(field['source_lexeme_original'].encode()).hexdigest(),sp['exact_source_sha256'])
        for source in ['archive_url: "x"\n','fonts {\n config_yaml: "x"\n}\n','source {\n config_yaml: 1\n}\n','source {\n execute: "x"\n}\n']:
            with self.subTest(source=source),self.assertRaises(ValueError):literal_metadata_fields(source)

    def test_complete_multiline_reserved_name_and_crlf_prefix_are_preserved(self):
        text='Copyright A\r\nCopyright B\r\nCopyright C\r\nwith Reserved Font Name Example.\r\n\r\nThis Font Software is licensed\r\n'
        p=complete_copyright_prefix(text);self.assertEqual(len(p['notice_copyright_prefix_original'].splitlines()),4);self.assertTrue(p['notice_copyright_prefix_original'].endswith('with Reserved Font Name Example.'));self.assertEqual(p['notice_original_line_ending_counts'],{'crlf':6,'bare_lf':0,'bare_cr':0});sp=p['notice_copyright_prefix_span'];self.assertEqual(text[:sp['unicode_end']],p['notice_copyright_prefix_original'])
        for text in ['', 'Copyright A', '\n\nCopyright A', 'Copyright A\nnot a copyright prefix\n\nlicense', 'Copyright A\nwith Reserved Font Name X.\nCopyright B\n\nlicense']:
            with self.subTest(text=text),self.assertRaises(ValueError):complete_copyright_prefix(text)


class PairingAndActualReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-002-plan.json').read_bytes());cls.items=[]
        for candidate in cls.plan['frozen_original_pairing_unresolved_reference_candidates']:
            ur=candidate['original_scoped_pairing_unresolved_ref'];pr=candidate['original_pairing_example_ref'];pair=resolve(pr)
            cls.items.append({'unresolved':resolve(ur),'unresolved_ref':ur,'pair':pair,'pair_ref':pr,'article':resolve(pair['source_article_ref'])})
        mf=cls.plan['source_only_profile_output']+'/manifest.json';cls.profiles=[{'row':row,'namespace':'source_only','revision':cls.plan['source_revision'],'ref':source_ref(mf,'family-profiles.jsonl',row,'profile_id')} for row in rows(ROOT/Path(mf).parent/'family-profiles.jsonl')]

    def test_pairing_positions_cannot_be_transposed_replaced_or_interpreted_as_votes(self):
        self.assertEqual(len(select_pairing_resolutions(self.items,self.profiles)),2)
        for position in [True,-1,2]:
            changed=copy.deepcopy(self.items);changed[0]['unresolved']['source_name_position_original']=position
            with self.subTest(position=position),self.assertRaises(ValueError):select_pairing_resolutions(changed,self.profiles)
        changed=copy.deepcopy(self.items);changed[0]['unresolved']['source_name_position_original']=1-changed[0]['unresolved']['source_name_position_original']
        with self.assertRaises(ValueError):select_pairing_resolutions(changed,self.profiles)
        for field in ['human_preference_vote_or_strict_pairwise_relation','font_license_design_identity_or_measured_visual_compatibility_inferred']:
            changed=copy.deepcopy(self.items);changed[0]['pair'][field]=True
            with self.subTest(field=field),self.assertRaises(ValueError):select_pairing_resolutions(changed,self.profiles)

    def test_prior_pairing_positions_duplicates_changed_refs_and_revision_boundaries(self):
        with self.assertRaises(ValueError):select_pairing_resolutions(self.items+self.items[:1],self.profiles)
        used={(digest(self.items[0]['pair_ref']),self.items[0]['unresolved']['source_name_position_original'])}
        with self.assertRaises(ValueError):select_pairing_resolutions(self.items,self.profiles,used)
        changed=copy.deepcopy(self.items);changed[0]['pair_ref']['record_sha256']='0'*64
        with self.assertRaises(ValueError):select_pairing_resolutions(changed,self.profiles)
        changed=copy.deepcopy(self.items)
        for item in changed:item['article']['source_revision']='f'*40
        self.assertEqual(select_pairing_resolutions(changed,self.profiles),[])
        changed=copy.deepcopy(self.profiles);changed[0]['row']['native_font_availability_rechecked']=True
        with self.assertRaises(ValueError):select_pairing_resolutions(self.items,changed)
        changed=copy.deepcopy(self.profiles);other=copy.deepcopy(changed[1]);other['row']['profile_id']='source-font-family-other';changed.append(other)
        with self.assertRaises(ValueError):select_pairing_resolutions(self.items,changed)

    def test_nine_current_mention_refs_exclude_all_six_frozen_resolution_identities(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];current=rows(new/'original-unresolved-profile-resolution-overlays.jsonl');old=[]
        for mf in self.plan['frozen_prior_source_profile_resolution_manifests']:old+=rows(ROOT/Path(mf).parent/'original-unresolved-profile-resolution-overlays.jsonl')
        new_refs={digest(r['original_source_font_mention_ref']) for r in current};old_refs={digest(r['original_source_font_mention_ref']) for r in old};self.assertEqual((len(new_refs),len(old_refs)),(9,6));self.assertFalse(new_refs&old_refs)
        self.assertEqual([r['source_name_original'] for r in current].count('Roboto Flex'),5)
        m=json.loads((new/'manifest.json').read_bytes());self.assertEqual(m['counts']['new_original_copyright_url_wording_contexts'],1);self.assertNotIn('new_original_copyright_date_wording_contexts',m['counts'])

    def test_actual_notice_axis_and_all_new_reference_hashes_retain_original_boundaries(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output'];contexts=rows(new/'publisher-metadata-provenance-contexts.jsonl');q=next(r for r in contexts if r['source_family_name_original']=='Quattrocento Sans');rob=next(r for r in contexts if r['source_family_name_original']=='Roboto Flex')
        self.assertEqual(len(q['notice_copyright_prefix_original'].splitlines()),4);self.assertTrue(q['notice_copyright_prefix_original'].endswith('with Reserved Font Name Quattrocento Sans.'));self.assertEqual(rob['notice_original_line_ending_counts'],{'crlf':93,'bare_lf':0,'bare_cr':0})
        variants=next(p['row'] for p in self.profiles if p['row']['name']=='Roboto Flex');self.assertEqual(len(variants['axes']),13);self.assertEqual(variants['font_variants'][0]['weight'],400);self.assertEqual(next(a for a in variants['axes'] if a['tag']=='wght'),{'tag':'wght','min_value':100.0,'max_value':1000.0})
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
        self.assertGreater(seen,75)


if __name__=='__main__':unittest.main()
