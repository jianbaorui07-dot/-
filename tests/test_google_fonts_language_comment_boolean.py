import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build_google_fonts_source_profile_links import checked
from distill_rico_annotation_metadata import digest
from google_fonts_family_language_comments import literal_metadata_fields
from google_fonts_family_metadata_C_strings import literal_metadata_fields as old_literal_fields
from google_fonts_source_profile_resolution_ancestry_v6 import verified_seven_resolution_ancestry


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(reference):
    row=next(row for row in rows(ROOT/reference['path']) if row.get('sample_id',row.get('profile_id'))==reference['record_id'])
    if digest(row)!=reference['record_sha256']:raise ValueError('Changed immutable source record')
    return row


class LanguageCommentParserTests(unittest.TestCase):
    def test_explicit_false_boolean_differs_from_absence_string_and_number(self):
        field=literal_metadata_fields('is_noto: false\n')['literal_scalar_fields_original'][0]
        self.assertIs(field['decoded_value_original'],False)
        self.assertEqual((field['source_lexeme_original'],field['source_storage_kind']),('false','textproto_boolean_literal'))
        absent=literal_metadata_fields('name: "Example"\n')['literal_scalar_fields_original']
        self.assertFalse(any(row['source_field_original']=='is_noto' for row in absent))
        for source in ['is_noto: "true"\n','is_noto: 1\n','name: true\n','fonts {\n  weight: true\n}\n','fonts {\n  is_noto: true\n}\n','unknown: "x"\n']:
            with self.assertRaises(ValueError):literal_metadata_fields(source)
        with self.assertRaises(ValueError):old_literal_fields('is_noto: true\n')

    def test_hash_and_escaped_quote_inside_string_are_distinct_from_whole_unicode_comment(self):
        source='name: "hash # remains string"\nlanguages: '+r'"é\"#x"'+'\t  # literal café # unchanged\n'
        parsed=literal_metadata_fields(source);field=parsed['literal_scalar_fields_original'][1];comment=parsed['literal_inline_comments_original'][0]
        self.assertEqual(field['decoded_value_original'],'é"#x')
        self.assertEqual(comment['comment_original'],'# literal café # unchanged')
        self.assertEqual(comment['source_scalar_field_position'],1)
        for position,expected in [(field['source_value_span'],r'"é\"#x"'),(comment['source_comment_span'],comment['comment_original']),(comment['source_value_to_comment_gap_span'],'\t  ')]:
            self.assertEqual(source[position['unicode_start']:position['unicode_end']],expected)
            self.assertEqual(source.encode()[position['utf8_byte_start']:position['utf8_byte_end']],expected.encode())
            self.assertEqual(position['exact_source_sha256'],hashlib.sha256(expected.encode()).hexdigest())
        with self.assertRaises(ValueError):literal_metadata_fields('name: "Example" # unreviewed comment scope\n')

    def test_repeated_language_codes_and_missing_comment_are_not_collapsed_or_filled(self):
        parsed=literal_metadata_fields('languages: "af_Latn"  # Afrikaans\nlanguages: "af_Latn"\nlanguages: "zu_Latn"  # Zulu\n')
        fields=parsed['literal_scalar_fields_original'];comments=parsed['literal_inline_comments_original']
        self.assertEqual([(row['source_field_occurrence_ordinal'],row['decoded_value_original']) for row in fields],[(0,'af_Latn'),(1,'af_Latn'),(2,'zu_Latn')])
        self.assertEqual([row['source_scalar_field_position'] for row in comments],[0,2])
        self.assertFalse(any(row['source_scalar_field_position']==1 for row in comments))


class ActualLanguageSourceAndAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-source-profile-resolutions-008-plan.json').read_bytes())
        cls.output=ROOT/cls.plan['source_provenance_and_resolution_output'];cls.expected=cls.plan['frozen_prior_source_profile_resolution_manifests'];cls.entries=[]
        for path,h in cls.expected.items():
            m,g=checked(ROOT/path,h);cls.entries.append((path,h,m,g))
        cls.knowledge=cls.entries[-1][2]['input_fingerprint']['all_knowledge_parent_manifests'];cls.profiles=cls.plan['accepted_prior_source_only_parent_manifests']
        cls.contexts=rows(cls.output/'publisher-metadata-provenance-contexts.jsonl')

    def ancestry(self,entries=None,expected=None):
        return verified_seven_resolution_ancestry(self.entries if entries is None else entries,self.expected if expected is None else expected,self.knowledge,self.profiles)

    def test_seven_manifest_ancestry_keeps_thirty_edges_and_twenty_seven_indexes_separate(self):
        value=self.ancestry();self.assertEqual((value['old_resolution_manifest_count'],len(value['old_resolved_mention_identities']),value['old_context_resolution_indexes']),(7,30,27))
        with self.assertRaises(ValueError):self.ancestry(entries=self.entries[:6])
        changed=copy.deepcopy(self.entries);changed[6][2]['input_fingerprint']['frozen_prior_source_profile_resolution_manifests'].pop(next(iter(self.expected)))
        with self.assertRaises(ValueError):self.ancestry(entries=changed)
        changed=copy.deepcopy(self.entries);changed[6][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']=changed[0][3]['original-unresolved-profile-resolution-overlays.jsonl'][0]['original_source_font_mention_ref']
        with self.assertRaises(ValueError):self.ancestry(entries=changed)
        changed=copy.deepcopy(self.entries);changed[6][2]['new_native_original_files']=1
        with self.assertRaises(ValueError):self.ancestry(entries=changed)

    def test_all_775_actual_language_occurrences_774_comments_and_ak_absence_resolve(self):
        context=next(row for row in self.contexts if row['source_family_name_original']=='Noto Serif')
        fields=context['literal_scalar_fields_original'];comments=context['literal_inline_comments_original'];language=rows(self.output/'original-language-comment-boolean-contexts.jsonl')[0]
        self.assertEqual(resolve(language['original_publisher_metadata_context_ref']),context)
        source_reference=context['source_metadata_reference'];raw=(ROOT/self.plan['cache']/source_reference['git_blob_sha']).read_bytes();self.assertEqual(hashlib.sha256(raw).hexdigest(),source_reference['sha256']);text=raw.decode()
        associations=language['original_language_to_inline_comment_associations_in_original_order'];self.assertEqual((len(associations),len(comments)),(775,774))
        absent=[]
        for ordinal,association in enumerate(associations):
            field=fields[association['source_scalar_field_position']]
            self.assertEqual((association['source_language_occurrence_ordinal'],field['source_field_occurrence_ordinal'],field['source_field_original']),(ordinal,ordinal,'languages'))
            if association['source_inline_comment_present']:
                comment=comments[association['source_inline_comment_position']]
                self.assertEqual((comment['source_scalar_field_position'],comment['source_field_occurrence_ordinal']),(association['source_scalar_field_position'],ordinal))
                for name in ['source_comment_span','source_value_to_comment_gap_span']:
                    position=comment[name];original=text[position['unicode_start']:position['unicode_end']]
                    self.assertEqual(raw[position['utf8_byte_start']:position['utf8_byte_end']],original.encode())
                    self.assertEqual(hashlib.sha256(original.encode()).hexdigest(),position['exact_source_sha256'])
                self.assertEqual(text[comment['source_comment_span']['unicode_start']:comment['source_comment_span']['unicode_end']],comment['comment_original'])
            else:
                absent.append(field['decoded_value_original']);self.assertNotIn('source_inline_comment_position',association)
        self.assertEqual(absent,['ak_Latn'])
        boolean=language['original_explicit_is_noto_field_occurrence']['source_field_original'];self.assertIs(boolean['decoded_value_original'],True);self.assertEqual(boolean['source_lexeme_original'],'true')
        self.assertIs(language['language_or_is_noto_claim_promoted_to_verified_native_glyph_coverage'],False)

    def test_Playfair_repeated_categories_variant_wording_and_Inter_repository_scopes_stay_original(self):
        playfair=next(row for row in self.contexts if row['source_family_name_original']=='Playfair')
        categories=[field for field in playfair['literal_scalar_fields_original'] if not field['source_scope_original'] and field['source_field_original']=='category']
        self.assertEqual([(field['source_field_occurrence_ordinal'],field['decoded_value_original']) for field in categories],[(0,'DISPLAY'),(1,'SERIF')])
        wording=rows(self.output/'copyright-wording-source-contexts.jsonl')[0];values=[field['source_field_original']['decoded_value_original'] for field in wording['original_variant_copyright_field_occurrences']]
        self.assertIn('clauseggers/Playfair',values[0]);self.assertIn('googlefonts/Playfair',values[1]);self.assertEqual(values[1],wording['notice_copyright_prefix_original']);self.assertIs(wording['metadata_or_notice_rewritten'],False)
        repository=rows(self.output/'original-source-repository-scope-contexts.jsonl')[0];self.assertTrue(repository['separate_original_source_repository_field_occurrence']['source_field_original']['decoded_value_original'].endswith('/inter-gf-tight'));self.assertTrue(repository['notice_copyright_prefix_original'].endswith('/inter-tight)'));self.assertIs(repository['source_repositories_equated_or_native_archive_followed'],False)

    def test_new_three_refs_resolve_with_bounded_refinement_and_no_old_record_rewrite(self):
        links=rows(self.output/'original-unresolved-profile-resolution-overlays.jsonl');indexes=rows(self.output/'original-context-resolution-index-deltas.jsonl');self.assertEqual((len(links),len(indexes)),(3,3))
        self.assertFalse({digest(row['original_source_font_mention_ref']) for row in links}&self.ancestry()['old_resolved_mention_identities'])
        count=0
        def walk(value):
            nonlocal count
            if isinstance(value,dict):
                if set(value)=={'source_manifest','path','record_id','record_sha256'}:resolve(value);count+=1
                for child in value.values():walk(child)
            elif isinstance(value,list):
                for child in value:walk(child)
        manifest=json.loads((self.output/'manifest.json').read_bytes())
        for entry in manifest['outputs']:
            for row in rows(self.output/entry['path']):walk(row)
        self.assertGreater(count,25)
        boundary=json.loads((ROOT/manifest['derived_payload_boundary_refinement']).read_bytes());self.assertEqual(boundary['previous_maximum_new_payload_bytes'],self.plan['maximum_new_payload_bytes'])
        files=list(self.output.iterdir())+list((ROOT/self.plan['source_only_profile_output']).iterdir())
        self.assertLessEqual(sum(file.stat().st_size for file in files),1572864);self.assertLessEqual(max(file.stat().st_size for file in files),1048576)
        self.assertEqual((manifest['new_native_original_files'],manifest['new_human_preference_votes'],manifest['new_original_author_prose_samples']),(0,0,0));self.assertIs(manifest['old_artifacts_rewritten'],False)


if __name__=='__main__':unittest.main()
