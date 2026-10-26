import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_lunara import build_samples, source_split


class LunaraSampleTests(unittest.TestCase):
    def fixture(self, same=False):
        def image(field, sha, pixel):return {'source_path': '0-0/record-'+field+'-bytes.jpg', 'role': 'image', 'sha256': sha, 'pixel_sha': pixel}
        a=image('original_image', 'a'*64, 'b'*64);b=image('variant_image', 'a'*64 if same else 'c'*64, 'b'*64 if same else 'd'*64)
        annotation={'source_path': '0-0/record.json', 'sha256': 'e'*64, 'role': 'annotation'}
        record={'source': 'lunara-variations', 'source_record_id': '0-0', 'source_url': 'https://example.org/dataset',
                'metadata': {'parquet': 'data/train-00000-of-00017.parquet', 'row': 0}, 'assets': [a,b,annotation]}
        metadata={'original_image': {'bytes': {'asset': a['source_path']}, 'path': 'original.jpg'},
                  'variant_image': {'bytes': {'asset': b['source_path']}, 'path': 'variant.jpg'},
                  'base_prompt': 'Original prompt', 'variation_prompt': 'Original prompt' if same else 'Variant prompt',
                  'semantic_category_changes': [] if same else ['color_tone'], 'variation_set': 1.0, 'prompt_topic': 'Source topic'}
        return {'lunara-variations': [record]}, {('lunara-variations','0-0'): metadata}

    def test_identity_baseline_is_retained_and_excluded_from_change_targets(self):
        catalogs,annotations=self.fixture(same=True);before=copy.deepcopy((catalogs,annotations))
        families,summary=build_samples(catalogs,annotations);row=families['variation-records'][0]
        self.assertTrue(row['identity_baseline']);self.assertFalse(row['change_target_candidate'])
        self.assertEqual(families['change-candidates'], []);self.assertEqual(summary['identity_baseline_rows_retained'],1)
        self.assertEqual((catalogs,annotations),before)

    def test_nonidentical_variation_is_not_a_preference_or_assigned_training_row(self):
        families,summary=build_samples(*self.fixture());row=families['variation-records'][0]
        self.assertTrue(row['change_target_candidate']);self.assertIsNone(row['human_preference_label'])
        self.assertFalse(row['eligible_for_training']);self.assertEqual(row['source_split'],'train')
        self.assertEqual(row['relationship_direction'],'original_to_variant_not_chosen_over_rejected')
        self.assertEqual(summary['human_preference_labels_created'],0)
        self.assertEqual(row['source_annotation']['variation_set'],1.0)

    def test_reencoded_same_pixels_remain_an_identity_baseline(self):
        catalogs,annotations=self.fixture();catalogs['lunara-variations'][0]['assets'][1]['pixel_sha']='b'*64
        annotations[('lunara-variations','0-0')]['semantic_category_changes']=[]
        row=build_samples(catalogs,annotations)[0]['variation-records'][0]
        self.assertFalse(row['same_exact_file']);self.assertTrue(row['same_normalized_pixels'])
        self.assertTrue(row['identity_baseline']);self.assertFalse(row['change_target_candidate'])

    def test_null_changes_or_prompts_are_preserved_and_not_filled(self):
        catalogs,annotations=self.fixture();raw=annotations[('lunara-variations','0-0')]
        raw['semantic_category_changes']=None;raw['base_prompt']=None;raw['variation_prompt']=None
        row=build_samples(catalogs,annotations)[0]['variation-records'][0]
        self.assertIsNone(row['source_annotation']['semantic_category_changes']);self.assertIsNone(row['prompt_text_unchanged'])
        self.assertFalse(row['change_target_candidate']);self.assertIn('missing_null_or_invalid_declared_change_list',row['candidate_review_flags'])

    def test_contexts_keep_float_values_subset_limits_and_image_split_constraints(self):
        families,_=build_samples(*self.fixture());context=families['contexts'][0]
        self.assertEqual(context['source_variation_set'],1.0)
        self.assertEqual(context['full_published_group_completeness'],'not_determined_from_formal_subset')
        self.assertIn('file-sha256:'+'a'*64,context['split_constraint_keys'])
        self.assertIn('pixel-sha256:'+'d'*64,context['split_constraint_keys'])

    def test_foreign_image_placeholder_or_unknown_source_split_fails_closed(self):
        catalogs,annotations=self.fixture();annotations[('lunara-variations','0-0')]['variant_image']['bytes']['asset']='other/record-variant_image-bytes.jpg'
        with self.assertRaisesRegex(ValueError,'image placeholder'):
            build_samples(catalogs,annotations)
        with self.assertRaisesRegex(ValueError,'source split'):
            source_split('unassigned.parquet')
        self.assertEqual(source_split('data/test-00000-of-00001.parquet'),'test')


if __name__=='__main__':unittest.main()
