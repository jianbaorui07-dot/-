import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from google_fonts_family_metadata_provenance import literal_metadata_fields, select_resolutions
from google_fonts_knowledge_source import source_ref
from distill_rico_annotation_metadata import digest


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]


class MetadataProvenanceTests(unittest.TestCase):
    def test_unicode_crlf_empty_presence_numeric_zero_and_inert_strings(self):
        text='name: "Écriture"\r\ndesigner: ""\r\naxes {\r\n  tag: "MONO"\r\n  min_value: 0.0\r\n  max_value: 1.0\r\n}\r\nsource {\r\n}\r\nminisite_url: "https://example.test/$(do-not-run)"\r\n'
        parsed=literal_metadata_fields(text);fields=parsed['literal_scalar_fields_original'];self.assertEqual([f['decoded_value_original'] for f in fields],['Écriture','','MONO',0.0,1.0,'https://example.test/$(do-not-run)'])
        self.assertEqual(len(parsed['message_blocks_original']),2);self.assertEqual(parsed['message_blocks_original'][1]['source_scope_original'],[{'message_name_original':'source','message_occurrence_ordinal':0}])
        self.assertTrue(all(f['source_field_original']!='copyright' for f in fields))
        for field in fields:
            sp=field['source_value_span'];raw=text[sp['unicode_start']:sp['unicode_end']]
            self.assertEqual(raw,field['source_lexeme_original']);self.assertEqual(text.encode()[sp['utf8_byte_start']:sp['utf8_byte_end']],raw.encode());self.assertEqual(hashlib.sha256(raw.encode()).hexdigest(),sp['exact_source_sha256'])

    def test_unknown_code_scope_type_and_unbalanced_messages_fail_closed(self):
        for text in ['name: "x"\nexec {\n}\n','name: null\n','fonts {\n  weight: "400"\n}\n','axes {\n min_value: true\n}\n','source {\n commit: "abc"\n','}\n','name: "x"\n# run me\n','fonts {\n weight: 400.0\n}\n']:
            with self.subTest(text=text),self.assertRaises(ValueError):literal_metadata_fields(text)

    def test_repeated_messages_and_scalar_fields_retain_original_order(self):
        text='subsets: "latin"\nsubsets: "menu"\nsource {\n files {\n  source_file: "x.ttf"\n  dest_file: "static/x.ttf"\n }\n files {\n  source_file: "y.ttf"\n  dest_file: "y.ttf"\n }\n}\n'
        f=literal_metadata_fields(text)['literal_scalar_fields_original'];self.assertEqual([r['source_field_occurrence_ordinal'] for r in f[:2]],[0,1]);self.assertEqual([r['source_scope_original'][-1]['message_occurrence_ordinal'] for r in f[2:]],[0,0,1,1]);self.assertEqual([r['decoded_value_original'] for r in f],['latin','menu','x.ttf','static/x.ttf','y.ttf','y.ttf'])


class ExactResolutionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-001-plan.json').read_bytes());cls.items=[]
        for candidate in cls.plan['frozen_original_unresolved_reference_candidates']:
            ur=candidate['original_scoped_unresolved_ref'];mr=candidate['original_source_font_mention_ref']
            row=next(r for r in rows(ROOT/ur['path']) if r['sample_id']==ur['record_id']);mention=next(r for r in rows(ROOT/mr['path']) if r['sample_id']==mr['record_id'])
            cls.items.append({'unresolved':row,'unresolved_ref':ur,'mention':mention,'mention_ref':mr})
        mf=cls.plan['source_only_profile_output']+'/manifest.json';cls.profiles=[{'row':r,'namespace':'source_only','revision':cls.plan['source_revision'],'ref':source_ref(mf,'family-profiles.jsonl',r,'profile_id')} for r in rows(ROOT/Path(mf).parent/'family-profiles.jsonl')]

    def test_exact_case_revision_namespace_and_readiness_boundaries(self):
        self.assertEqual(len(select_resolutions(self.items,self.profiles)),6)
        changed=copy.deepcopy(self.items[:1]);changed[0]['unresolved']['source_name_original']=changed[0]['mention']['source_name_original']='newsreader';self.assertEqual(select_resolutions(changed,self.profiles),[])
        changed=copy.deepcopy(self.profiles)
        for p in changed:p['revision']=p['row']['metadata_reference']['revision']='f'*40
        self.assertEqual(select_resolutions(self.items,changed),[])
        for field,value in [('namespace','formal'),('native_font_availability_rechecked',True),('native_variant_or_visual_verification_performed',1)]:
            changed=copy.deepcopy(self.profiles)
            if field=='namespace':changed[0][field]=value
            else:changed[0]['row'][field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):select_resolutions(self.items,changed)

    def test_ambiguous_profile_duplicate_resolution_and_already_linked_mentions_fail(self):
        with self.assertRaises(ValueError):select_resolutions(self.items,self.profiles+self.profiles[:1])
        changed=copy.deepcopy(self.profiles);other=copy.deepcopy(changed[1]);other['row']['profile_id']='source-font-family-other';changed.append(other)
        with self.assertRaises(ValueError):select_resolutions(self.items,changed)
        with self.assertRaises(ValueError):select_resolutions(self.items+self.items[:1],self.profiles)
        other=copy.deepcopy(self.items[0]);other['unresolved_ref']['record_id']='different-old-unresolved-same-mention'
        with self.assertRaises(ValueError):select_resolutions(self.items+[other],self.profiles)
        with self.assertRaises(ValueError):select_resolutions(self.items,self.profiles,[self.items[0]['mention_ref']])

    def test_changed_original_identity_and_schema_boolean_are_rejected(self):
        changed=copy.deepcopy(self.items);changed[0]['mention_ref']['record_sha256']='0'*64
        with self.assertRaises(ValueError):select_resolutions(changed,self.profiles)
        changed=copy.deepcopy(self.items);changed[0]['mention'].pop('source_display_label_is_url_shaped')
        with self.assertRaises(ValueError):select_resolutions(changed,self.profiles)
        changed=copy.deepcopy(self.items);changed[0]['mention']['source_display_label_is_url_shaped']=None
        with self.assertRaises(ValueError):select_resolutions(changed,self.profiles)
        old='catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json';ur=rows(ROOT/Path(old).parent/'scope-unresolved-font-mentions.jsonl')[0];mr=ur['original_source_font_mention_ref'];mention=next(r for r in rows(ROOT/mr['path']) if r['sample_id']==mr['record_id'])
        self.assertNotIn('source_display_label_is_url_shaped',mention);self.assertEqual(select_resolutions([{'unresolved':ur,'unresolved_ref':source_ref(old,'scope-unresolved-font-mentions.jsonl',ur),'mention':mention,'mention_ref':mr}],self.profiles),[])

    def test_actual_artifact_all_references_resolve_to_exact_frozen_record_sha(self):
        new=ROOT/self.plan['source_provenance_and_resolution_output']/'manifest.json';m=json.loads(new.read_bytes());manifests=set(m['input_fingerprint']['all_knowledge_parent_manifests'])|set(self.plan['frozen_explicit_name_overlay_manifests'])|{self.plan['source_only_profile_output']+'/manifest.json',str(new.relative_to(ROOT))};registry={}
        for mf in manifests:
            p=ROOT/mf;pm=json.loads(p.read_bytes())
            for entry in pm['outputs']:
                if not entry['path'].endswith('.jsonl'):continue
                for row in rows(p.parent/entry['path']):
                    identity='sample_id' if 'sample_id' in row else 'profile_id' if 'profile_id' in row else None
                    if identity:
                        rr=source_ref(mf,entry['path'],row,identity);registry[rr['path'],rr['record_id']]=rr
        seen=0
        def walk(value):
            nonlocal seen
            if isinstance(value,dict):
                if set(value)=={'source_manifest','path','record_id','record_sha256'}:
                    key=(value['path'],value['record_id']);self.assertTrue(key in registry,'Missing actual metadata/knowledge reference');self.assertEqual(value,registry[key]);seen+=1
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        for entry in m['outputs']:
            for row in rows(new.parent/entry['path']):walk(row)
        self.assertGreater(seen,40)
        family={r['row']['name']:r['row'] for r in self.profiles};self.assertEqual(len(family['Fira Sans']['font_variants']),18)
        self.assertEqual(family['Newsreader']['axes'],[{'max_value':72.0,'min_value':6.0,'tag':'opsz'},{'max_value':800.0,'min_value':200.0,'tag':'wght'}]);self.assertEqual(family['Recursive']['font_variants'][0]['weight'],400);self.assertEqual(family['Recursive']['font_variants'][0]['full_name'],'Recursive Sans Linear Light');self.assertEqual(len(family['Recursive']['axes']),5)
        self.assertTrue(all('material' not in v and 'available_in_verified_corpus' not in v for p in family.values() for v in p['font_variants']))


if __name__=='__main__':unittest.main()
