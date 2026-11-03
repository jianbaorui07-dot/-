"""Whole original color-font rationale; caption names and pleasing claims stay source data."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_fonts_color_intro as producer
import validate_w3c_css_fonts_color_intro as audit
PLAN=ROOT/producer.PLAN;OUTPUT=ROOT/producer.OUTPUT
def read(p):return json.loads(p.read_bytes())
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(name):return [json.loads(v) for v in (OUTPUT/name).read_text().splitlines()]
def gaps():
    v=rows('primary-excluded-source-gaps.jsonl')[0];return [dict(zip(v['gap_columns'],r)) for r in v['source_gap_rows_in_original_order']]


class ColorFontIntroTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs=producer.inputs(PLAN);cls.p,cls.bp,_,_,cls.files,_,cls.text,cls.units=cls.inputs;cls.verified={};audit.prior.validate(ROOT/'catalog/distilled/w3c-css-fonts4/variation-settings-context-001',cls.verified)

    def test_complete142_original_files2195_records122_ranges_fixed_source_grant_full_NOTICE_independent_context(self):
        v=audit.validate(OUTPUT,self.verified);self.assertEqual((v['all_prior_original_knowledge_files_verified'],v['all_prior_original_knowledge_records_verified'],v['prior_Fonts_source_occurrence_ranges_verified']),(142,2195,122));self.assertTrue(v['all_eight_complete_contour_caption_emoji_two_controls_indexed_designer_palette_some_outline_segments_verified']);self.assertFalse(v['producer_imported_or_executed_by_auditor']);self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith((ROOT/self.bp['full_notice']['cache']).read_bytes()));d=rows('document-contexts.jsonl')[0];self.assertEqual(d['document_status_original'],'ED');self.assertEqual(d['work_status_original'],'Revising')

    def test_one_association_all_eight_complete_spans_exact_global_offsets_roles_and_heading_change(self):
        k=rows('original-knowledge.jsonl');self.assertEqual(len(k),1);self.assertEqual(len(k[0]['mandatory_complete_original_segments']),8);self.assertEqual(len(rows('source-occurrences.jsonl')),8);self.assertEqual([(u[0]['source_start_line'],u[0]['source_end_line']) for u in self.units],[(7541,7543),(7547,7547),(7552,7552),(7557,7557),(7560,7562),(7568,7575),(7598,7604),(7606,7608)])
        for i,(s,raw,plain,_) in enumerate(self.units):self.assertEqual(k[0]['mandatory_complete_original_segments'][i]['source_raw_segment_original'],self.text[s['unicode_start']:s['unicode_end']]);self.assertEqual(sha(raw.encode()),s['source_raw_segment_sha256']);self.assertEqual(k[0]['mandatory_complete_original_segments'][i]['derived_plain_text'],plain)
        self.assertNotEqual(self.units[5][0]['section_heading_chain_original'],self.units[6][0]['section_heading_chain_original'])

    def test_full_contours_and_colors_fixed_emoji_stylesheet_both_palette_selection_override_and_creation(self):
        for s in ('not just the contours describing the edges of glyphs,','but also the colors present inside the glyphs.'):self.assertIn(s,self.units[0][2])
        for s in ('For some uses, such as emoji,','having the colors fixed in the font is appropriate.','For others, there is a need to control the colors used from a stylesheet.'):self.assertIn(s,self.units[4][2])
        for s in ("The 'font-palette' property allows selecting one of several different palettes contained in the font.","The ''@font-palette-values'' rule allows overriding one or more colors from within a palette or even the creation of an entirely different palette."):self.assertIn(s,self.units[5][2])

    def test_all_literal_font_designer_attributions_Reem_trailing_space_and_source_path_case_not_canonical_joins(self):
        rs=rows('complete-source-figure-references.jsonl');names=['Multicolore, by Ivan Filipov','Magical Unicorn Neue Pro, by Arthur Reinders Folmer','Reem Kufi Ink, by Khaled Hosny and Santiago Orozco '];self.assertEqual([r['source_caption_inner_text_original'] for r in rs],names);self.assertEqual([r['source_image_attributes_in_original_order'][0][1] for r in rs],['images/multicolore.png','images/please.png','./images/Reem-Kufi.png']);self.assertIn('Orozco </figcaption>',self.units[3][1]);self.assertEqual(self.units[3][2],names[2].rstrip());self.assertTrue(rows('source-name-and-rights-scope.jsonl')[0]['source_font_and_designer_strings_are_literal_caption_attributions_not_canonical_identity_links']);self.assertFalse(rows('original-knowledge.jsonl')[0]['source_font_or_designer_names_fuzzy_joined_or_trailing_space_or_qualifiers_repaired'])

    def test_full_indexed_glyph_geometry_current_lookup_many_palettes_designer_pleasing_claim_and_some_outline_caveat(self):
        for s in ('colors are referenced by index when describing the geometry of each glyph.','resolved within a current active palette using a lookup table present inside the font.','many fonts contain multiple palettes,','each containing a set of complementary colors chosen by the font designer to provide pleasing visual results.'):self.assertIn(s,self.units[6][2])
        self.assertEqual(self.units[7][2],'In addition, some color font file formats provide a regular, uncolored glyph outline as well as the colored versions.');self.assertFalse(rows('original-knowledge.jsonl')[0]['source_designer_pleasing_claim_newly_empirically_visually_or_browser_verified']);self.assertTrue(rows('source-name-and-rights-scope.jsonl')[0]['source_designer_pleasing_visual_results_statement_not_new_preference_vote_or_visual_proof'])

    def test_three_complete_figures12image_attributes_nine_primary_gaps_reconstruct_full_envelope_without_raw_duplication(self):
        gs=gaps();self.assertEqual(len(gs),9);self.assertEqual(gs[0]['source_raw_gap_original'],'');self.assertEqual(gs[-1]['source_raw_gap_original'],'');parts=[]
        for i,u in enumerate(self.units):parts.extend([gs[i]['source_raw_gap_original'],u[1]])
        parts.append(gs[-1]['source_raw_gap_original']);e=self.p['source_envelope'];self.assertEqual(''.join(parts),self.text[e['unicode_start']:e['unicode_end']]);self.assertEqual(sha(''.join(parts).encode()),e['source_raw_envelope_sha256'])
        for v in rows('complete-source-figure-references.jsonl'):
            self.assertEqual(len(v['source_image_attributes_in_original_order']),4);self.assertEqual(sha(self.text[v['unicode_start']:v['unicode_end']].encode()),v['source_raw_figure_sha256']);self.assertTrue(v['source_raw_figure_content_retained_in_segments_and_primary_gaps_not_duplicated_here']);self.assertTrue(v['source_figure_not_independent_design_or_native_font_image_acceptance'])

    def test_WPT_one_path_two_inactive_comments_outside_training_no_instruction_execution_or_new_model(self):
        w=rows('source-WPT-reference.jsonl')[0];self.assertEqual(w['source_WPT_paths_in_original_order'],['font-colorization.html']);self.assertTrue(w['source_WPT_paths_are_provenance_not_tests_executed']);self.assertFalse(w['raw_content_duplicated_in_this_reference']);gs=gaps();self.assertIn(self.text[w['unicode_start']:w['unicode_end']],gs[w['primary_source_gap_ordinal']-1]['source_raw_gap_original'])
        cs=rows('source-inactive-comment-references.jsonl');self.assertEqual(len(cs),2)
        for v in cs:raw=self.text[v['unicode_start']:v['unicode_end']];self.assertTrue(raw.startswith('<!--'));self.assertFalse(v['active_training_prose']);self.assertIn(raw,gs[v['primary_source_gap_ordinal']-1]['source_raw_gap_original'])
        raw=(OUTPUT/'original-knowledge.jsonl').read_text();self.assertNotIn('Chromium Issue',raw);self.assertNotIn('<img',raw);self.assertNotIn('<wpt>',raw)

    def test_six_original_caption_markup_events_exact_global_offsets_independent_lexer_and_rejected_active_attributes(self):
        g=rows('compact-literal-markup-provenance.jsonl')[0];ev=[]
        for _,rs in g['source_occurrence_event_groups_in_original_order']:ev.extend(dict(zip(g['event_columns'],r)) for r in rs)
        self.assertEqual(len(ev),6);self.assertEqual({v['tag_original'] for v in ev},{'figcaption'})
        for v in ev:self.assertEqual(self.text[v['source_unicode_start']:v['source_unicode_end']],v['source_token_original']);self.assertEqual(v['source_attributes_as_inert_data'],[])
        for s,raw,_,_ in self.units:self.assertEqual(producer.parse_rich(raw,s['unicode_start']),audit.independent_rich(raw,s['unicode_start']))
        for raw in ('<script>x</script>','<img src="images/native.png">','<figcaption onclick="x">caption</figcaption>','<a href="https://example.com">x</a>','<!-- execute -->','<pre>render</pre>'):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):producer.parse_rich(raw,0)
                with self.assertRaises(AssertionError):audit.independent_rich(raw,0)

    def test_45631_payload1365_raw2727_envelope_six_Color4_manifests_not_new_colours_palettes_native_votes_or_task_completion(self):
        self.assertEqual(sum(v.stat().st_size for v in OUTPUT.iterdir()),45631);self.assertLessEqual(45631,self.p['maximum_new_payload_bytes']);m=read(OUTPUT/'manifest.json');self.assertEqual((m['counts']['source_raw_included_segment_bytes'],m['counts']['source_envelope_bytes']),(1365,2727));rs=rows('existing-Color4-manifest-references.jsonl');self.assertEqual(len(rs),6)
        for v in rs:self.assertEqual(sha((ROOT/v['manifest']).read_bytes()),v['manifest_sha256']);self.assertTrue(v['reference_not_new_sample_colour_palette_font_or_native_asset']);self.assertEqual(len([json.loads(s) for s in ((ROOT/v['manifest']).parent/'original-knowledge.jsonl').read_text().splitlines()]),v['existing_original_knowledge_records'])
        for k in ('new_document_source_candidates','new_independent_designs','new_original_images_archived','new_human_preference_votes','new_network_bytes'):self.assertIs(type(m[k]),int);self.assertEqual(m[k],0)
        self.assertIs(type(m['counts']['new_independent_figure_designer_font_palette_or_RGB_samples']),int);self.assertEqual(m['counts']['new_independent_figure_designer_font_palette_or_RGB_samples'],0);self.assertFalse(m['whole_Fonts_document_or_continuous_task_completed']);self.assertEqual(m['model_training'],'not_performed')

    def test_actual_readonly_repeat_old_corpus_Color4_outputs_scripts_source_NOTICE_SHA_mtime_and_exact_latest_handoff(self):
        paths=set(OUTPUT.iterdir())|{ROOT/n for n in self.files}|{ROOT/self.bp['cache']/self.bp['source_document']['git_blob_sha'],ROOT/self.bp['full_notice']['cache']}
        for v in self.p['existing_color_original_manifest_references']:
            mf=ROOT/v['manifest'];m=read(mf);paths.add(mf);paths.update(mf.parent/e['path'] for e in m['outputs']);paths.update(ROOT/'scripts'/n for n in m['input_fingerprint']['scripts'])
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn(producer.REPEAT,stream.getvalue());self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths});verify=producer.corpus_reader.verify_complete_corpus
        def missing(files):
            values=dict(files);values.pop(next(iter(values)));return verify(values)
        with patch.object(producer.corpus_reader,'verify_complete_corpus',side_effect=missing):
            with self.assertRaises(ValueError):producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact complete color-font intro context plan'):producer.inputs(path)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);plan=root/producer.PLAN;plan.parent.mkdir(parents=True);plan.write_bytes(PLAN.read_bytes());(root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir();(root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];bad=read(ROOT/latest);bad['next_work']['plan_sha256']='0'*64;(root/latest).write_text(json.dumps(bad)+'\n')
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=self.inputs):
                with self.assertRaisesRegex(ValueError,'Latest exact accepted color-font intro handoff'):producer.build(plan,root/producer.OUTPUT)

    def test_rehashed_lost_contours_some_palette_creation_designer_trailing_space_figure_colour_reuse_or_native_rights_rejected(self):
        def change(i,old,new):return lambda r:r[0]['mandatory_complete_original_segments'][i].update(derived_plain_text=r[0]['mandatory_complete_original_segments'][i]['derived_plain_text'].replace(old,new))
        cases=[('original-knowledge.jsonl',change(0,'not just the contours describing the edges of glyphs,','only colors,')),('original-knowledge.jsonl',change(4,'For some uses','For all uses')),('original-knowledge.jsonl',change(5,'or even the creation of an entirely different palette.','only existing palettes.')),('original-knowledge.jsonl',change(7,'some color font file formats','all color font file formats')),('original-knowledge.jsonl',lambda r:r[0].update(source_designer_pleasing_claim_newly_empirically_visually_or_browser_verified=True)),('complete-source-figure-references.jsonl',lambda r:r[2].update(source_caption_inner_text_original=r[2]['source_caption_inner_text_original'].rstrip())),('complete-source-figure-references.jsonl',lambda r:r[2]['source_image_attributes_in_original_order'][0].__setitem__(1,'images/reem-kufi.png')),('source-name-and-rights-scope.jsonl',lambda r:r[0].update(native_font_and_image_permissions_or_bytes_not_verified=False)),('existing-Color4-manifest-references.jsonl',lambda r:r.pop()),('compact-literal-markup-provenance.jsonl',lambda r:r[0]['source_occurrence_event_groups_in_original_order'][1][1].pop()),('primary-excluded-source-gaps.jsonl',lambda r:r[0]['source_gap_rows_in_original_order'].pop()),('source-inactive-comment-references.jsonl',lambda r:r[1].update(active_training_prose=True)),('source-WPT-reference.jsonl',lambda r:r[0].update(source_WPT_paths_are_provenance_not_tests_executed=False)),('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for member,fn in cases:
            with self.subTest(member=member),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(v) for v in path.read_text().splitlines()];fn(value);path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,ValueError,KeyError)):audit.validate(out,self.verified)
        for fn in [lambda m:m['counts'].update(new_independent_figure_designer_font_palette_or_RGB_samples=False),lambda m:m.update(frozen_prior_original_knowledge_files_checked=141),lambda m:m.update(new_document_source_candidates=1),lambda m:m.update(new_original_images_archived=1),lambda m:m.update(new_human_preference_votes=1),lambda m:m.update(whole_Fonts_document_or_continuous_task_completed=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'copy';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises(AssertionError):audit.validate(out,self.verified)


if __name__=='__main__':unittest.main()
