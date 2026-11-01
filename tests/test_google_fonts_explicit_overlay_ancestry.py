import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span
from google_fonts_explicit_overlay_ancestry import REPO,REVISION,GROUPS,cumulative_old_overlay_scope,original_hold_index,eligible_unheld_original_context


class OriginalOverlayAncestry(unittest.TestCase):
    def fixtures(self):
        first='a'*64;second='b'*64;m1={'source_repo':REPO,'source_revision':REVISION,'article_content_license':'CC-BY-SA-4.0','input_fingerprint':{'all_knowledge_parent_manifests':{'old.json':'c'*64}}};m2={**m1,'input_fingerprint':{'all_knowledge_parent_manifests':{'old.json':'c'*64,'next.json':'d'*64},'frozen_prior_explicit_name_overlay_manifest_sha256':first}};g1={name:[{'sample_id':'a-'+name+'-'+str(i)} for i in range(n)] for name,n in zip(GROUPS,[63,46,17,21])};g2={name:[{'sample_id':'b-'+name+'-'+str(i)} for i in range(n)] for name,n in zip(GROUPS,[34,18,16,26])}
        return [('catalog/distilled/google-fonts-knowledge/explicit-name-profiles-001/manifest.json',m1,g1,first),('catalog/distilled/google-fonts-knowledge/explicit-name-profiles-002/manifest.json',m2,g2,second)]

    def caption_fixture(self):
        text='External thesis caption α.';sp=span(text,0,len(text));h={'sample_id':'original-hold','source_path':'fixed/content.md','source_file_sha256':'f'*64,'source_span':sp,'scope':'complete_inside_figure_external_thesis_attribution_caption_provenance_only'};hr={'record_id':h['sample_id'],'record_sha256':digest(h),'source_manifest':'catalog/old/manifest.json','path':'catalog/old/source-scope-holds.jsonl'};row={'sample_id':'original-figure','source_path':h['source_path'],'source_file_sha256':h['source_file_sha256'],'source_caption_span':sp,'source_caption_text_original':text};rr={'record_id':row['sample_id'],'record_sha256':digest(row),'source_manifest':'catalog/old/manifest.json','path':'catalog/old/figure-source-associations.jsonl'};return h,hr,row,rr

    def test_both_old_ancestors_keep_complete_ids_counts_and_latest_context_map(self):
        old=self.fixtures();ids,counts,excluded=cumulative_old_overlay_scope(old);self.assertEqual(len(ids),97);self.assertEqual([counts[x] for x in GROUPS],[97,64,33,47]);self.assertEqual(excluded,old[-1][1]['input_fingerprint']['all_knowledge_parent_manifests'])

    def test_hash_context_map_grant_or_missing_ancestor_cannot_change(self):
        old=self.fixtures();cases=[]
        bad=copy.deepcopy(old);bad[1][1]['input_fingerprint']['frozen_prior_explicit_name_overlay_manifest_sha256']='e'*64;cases.append(bad)
        bad=copy.deepcopy(old);bad[1][1]['input_fingerprint']['all_knowledge_parent_manifests']['old.json']='e'*64;cases.append(bad)
        bad=copy.deepcopy(old);bad[1][1]['input_fingerprint']['all_knowledge_parent_manifests']={'old.json':'c'*64};cases.append(bad)
        bad=copy.deepcopy(old);bad[1][1]['article_content_license']='code-license-only';cases.append(bad);cases.extend([old[:1],old[1:],old[::-1]])
        for prior in cases:
            with self.assertRaises(ValueError):cumulative_old_overlay_scope(prior)

    def test_duplicate_old_mentions_or_reference_ids_fail_instead_of_first_match(self):
        for name in GROUPS:
            old=self.fixtures();old[1][2][name][0]['sample_id']=old[0][2][name][0]['sample_id']
            with self.assertRaises(ValueError):cumulative_old_overlay_scope(old)
        old=self.fixtures();old[0][2][GROUPS[0]][1]['sample_id']=old[0][2][GROUPS[0]][0]['sample_id']
        with self.assertRaises(ValueError):cumulative_old_overlay_scope(old)

    def test_exact_inside_caption_provenance_hold_is_excluded_with_immutable_refs(self):
        hold,hr,row,rr=self.caption_fixture();index=original_hold_index([(hold,hr)]);eligible,excluded=eligible_unheld_original_context('accepted_original_image_caption',row,rr,index);self.assertIsNone(eligible);self.assertEqual(excluded,{'source_context_ref':rr,'source_caption_hold_ref':hr,'source_context_is_inside_caption_held_provenance_not_author_text':True})
        row={**row,'source_caption_is_external_provenance_held':True,'source_external_caption_hold_ref':hr};self.assertIsNone(eligible_unheld_original_context('accepted_original_image_caption',row,rr,index)[0]);self.assertEqual(row['source_caption_text_original'],'External thesis caption α.')

    def test_orphan_hold_unknown_scope_and_bad_record_sha_never_become_eligible(self):
        hold,hr,row,rr=self.caption_fixture();index=original_hold_index([(hold,hr)]);flagged={**row,'source_caption_is_external_provenance_held':True,'source_external_caption_hold_ref':hr}
        for image,idx in [(flagged,{}),({**flagged,'source_file_sha256':'e'*64},index),({**flagged,'source_external_caption_hold_ref':{**hr,'record_id':'other'}},index),({**flagged,'source_caption_is_external_provenance_held':False},index)]:
            with self.assertRaises(ValueError):eligible_unheld_original_context('accepted_original_image_caption',image,rr,idx)
        with self.assertRaises(ValueError):original_hold_index([(hold,hr),(hold,hr)])
        with self.assertRaises(ValueError):original_hold_index([(hold,{**hr,'record_sha256':'0'*64})])
        bad={**hold,'scope':'unreviewed_scope'};badref={**hr,'record_sha256':digest(bad)}
        with self.assertRaises(ValueError):eligible_unheld_original_context('accepted_original_image_caption',row,rr,original_hold_index([(bad,badref)]))

    def test_unheld_caption_absence_and_original_prose_eligibility_are_preserved(self):
        hold,hr,row,rr=self.caption_fixture();self.assertEqual(eligible_unheld_original_context('accepted_original_image_caption',row,rr,{}),(('source_caption_text_original','source_caption_span'),None));self.assertEqual(eligible_unheld_original_context('accepted_original_image_caption',{**row,'source_caption_text_original':None,'source_caption_span':None},rr,{}),(None,None));self.assertEqual(eligible_unheld_original_context('accepted_original_prose_occurrence',{'original_knowledge_ref':{}},rr,{}),(('original_knowledge_ref','source_span'),None))
        video={'source_caption_status':'present_external_attribution_text_held','source_caption_markup_original':None};self.assertEqual(eligible_unheld_original_context('accepted_unquoted_video_caption',video,rr,{}),(None,None))

    def test_all_new_mentions_profiles_held_exclusions_and_index_refs_resolve(self):
        root=Path(__file__).resolve().parents[1];mf='catalog/distilled/google-fonts-knowledge/explicit-name-profiles-003/manifest.json';m=json.loads((root/mf).read_bytes());cache={};visited=[]
        def records(path):
            p=(root/path).resolve();self.assertTrue(p.is_relative_to(root) and path.startswith('catalog/') and path.endswith('.jsonl'),'Unexpected reference '+path)
            if path not in cache:
                rows=[json.loads(line) for line in p.read_text().splitlines()];cache[path]={r.get('sample_id',r.get('profile_id')):r for r in rows}
            return cache[path]
        def visit(value):
            if isinstance(value,dict):
                if 'source_manifest' in value and 'record_id' in value:
                    rows=records(value['path']);self.assertTrue(value['record_id'] in rows,'Missing record '+value['record_id']);self.assertEqual(digest(rows[value['record_id']]),value['record_sha256']);visited.append(value)
                for child in value.values():visit(child)
            elif isinstance(value,list):
                for child in value:visit(child)
        for entry in m['outputs']:
            for row in records(str(Path(mf).parent/entry['path'])).values():visit(row)
        self.assertGreater(len(visited),50);self.assertEqual(m['counts']['old_explicit_source_mentions_frozen'],97);self.assertEqual(m['counts']['original_held_inside_caption_context_exclusions'],3);self.assertEqual(m['new_original_knowledge_samples'],0)


if __name__=='__main__':unittest.main()
