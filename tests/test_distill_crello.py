import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_crello import build_samples, source_split


class CrelloDistillationTests(unittest.TestCase):
    def fixture(self):
        def asset(path,role):return {'source_path':path,'sha256':'a'*64,'archive':'verified.tar','member':path,'role':role}
        render=asset('design/render.jpg','image');parameters=asset('design/record.json','annotation');component=asset('design/component.png','image')
        annotation=asset('data/train-00000-of-00001.parquet','annotation')
        design={'design_id':'design','width':100,'height':50,'category':'poster','format':'Poster',
            'design_intent':'Source synthetic brief','description':None,'aesthetic_notes':None,
            'annotation_variants':[{'id':'design','intention':'Source synthetic brief','description':None,'split_file':annotation['source_path']}],
            'features':{'element_count':1,'font_families':['Source Font'],'elements':[{'left':-1.5,'normalized_bounds':[-0.015,0,1.2,1]}]},
            'assets':{'render':render,'parameters':parameters},'component_assets':[component],
            'annotation_origin':'OpenCOLE model-generated','licenses':{'layout':'CDLA-Permissive-2.0','annotations':'Apache-2.0'},'source_urls':['https://example.com']}
        record={'source_record_id':'design','metadata':{'parquet':'data/test-00000-of-00004.parquet','row':7},'assets':[render,parameters,component]}
        return [design],[record],{annotation['source_path']:annotation}

    def test_layout_test_split_is_not_overridden_by_train_annotation(self):
        designs,records,annotations=self.fixture();output,summary=build_samples(designs,records,annotations)
        self.assertEqual(output[0]['source_splits'],{'crello':'test','opencole':'train'})
        self.assertEqual(output[0]['usage'],'held_out_evaluation')
        self.assertFalse(output[0]['eligible_for_training'])
        self.assertEqual(summary['layout_test_with_train_annotation'],1)

    def test_training_requires_both_source_splits_and_a_source_intent(self):
        designs,records,annotations=self.fixture();records[0]['metadata']['parquet']='data/train-00000-of-00034.parquet'
        self.assertTrue(build_samples(designs,records,annotations)[0][0]['eligible_for_training'])
        designs[0]['design_intent']=None;designs[0]['annotation_variants'][0]['intention']=None
        self.assertFalse(build_samples(designs,records,annotations)[0][0]['eligible_for_training'])

    def test_negative_coordinates_empty_descriptions_and_null_notes_stay_unchanged(self):
        designs,records,annotations=self.fixture();original=copy.deepcopy(designs)
        output,_=build_samples(designs,records,annotations)
        self.assertEqual(output[0]['target_layout'],designs[0]['features'])
        self.assertEqual(output[0]['target_layout']['elements'][0]['left'],-1.5)
        self.assertIsNone(output[0]['source_description']);self.assertIsNone(output[0]['source_aesthetic_notes'])
        self.assertEqual(designs,original)

    def test_material_pointer_and_annotation_identity_must_match_sources(self):
        designs,records,annotations=self.fixture();designs=copy.deepcopy(designs)
        designs[0]['assets']['render']['sha256']='b'*64
        with self.assertRaisesRegex(ValueError,'material pointer'):
            build_samples(designs,records,annotations)
        designs,records,annotations=self.fixture();designs[0]['annotation_variants'][0]['id']='other'
        with self.assertRaisesRegex(ValueError,'annotation differs'):
            build_samples(designs,records,annotations)

    def test_ambiguous_annotation_variants_and_wrong_element_count_fail_closed(self):
        designs,records,annotations=self.fixture();designs[0]['annotation_variants']*=2
        with self.assertRaisesRegex(ValueError,'variants require'):
            build_samples(designs,records,annotations)
        designs,records,annotations=self.fixture();designs[0]['features']['element_count']=2
        with self.assertRaisesRegex(ValueError,'element count'):
            build_samples(designs,records,annotations)

    def test_source_split_must_be_explicit_and_designs_one_to_one(self):
        with self.assertRaisesRegex(ValueError,'source split'):
            source_split('unassigned.parquet')
        designs,records,annotations=self.fixture()
        with self.assertRaisesRegex(ValueError,'Duplicate design'):
            build_samples(designs*2,records,annotations)


if __name__=='__main__':unittest.main()
