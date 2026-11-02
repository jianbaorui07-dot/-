"""Real complete Lab note/list passages, source relations and rejection boundaries."""
import contextlib
import copy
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
import distill_w3c_css_color_structured as producer
import validate_w3c_css_color_structured as audit

PLAN=ROOT/'intake/discovery/20261102-w3c-css-color4-structured-001-plan.json'
OUTPUT=ROOT/'catalog/distilled/w3c-css-color4/structured-001'


def read(path):return json.loads(path.read_bytes())
def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(name):return [json.loads(x) for x in (OUTPUT/name).read_text().splitlines()]


class StructuredTests(unittest.TestCase):
    def test_full_actual_source_independent_XML_and_prior_versions(self):
        v=audit.validate(OUTPUT)
        self.assertEqual(v['counts_checked']['new_unique_original_structured_knowledge_samples'],2)
        self.assertEqual(v['counts_checked']['complete_blank_line_source_members'],6)
        self.assertEqual(v['counts_checked']['original_ordered_definition_relations'],3)
        self.assertEqual(v['counts_checked']['new_complete_simple_paragraphs_claimed'],0)
        self.assertTrue(v['independent_XML_tree_and_raw_definition_span_algorithms'])
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_complete_context_source_list_order_and_final_caveat(self):
        knowledge=rows('original-knowledge.jsonl')
        note,passage=knowledge
        self.assertIn('lab(29.567% 68.298 -112.0294)',note['source_raw_passage_original'])
        self.assertIn('lab(97.607% -15.753 93.388)',note['source_raw_passage_original'])
        self.assertEqual([x['type'] for x in passage['derived_structured_text']],['paragraph','definition_list','paragraph','paragraph','paragraph'])
        items=passage['derived_structured_text'][1]['items']
        self.assertEqual([x['term'] for x in items],['Hue linearity','Hue uniformity','Over-prediction of high Chroma differences'])
        self.assertIn('noticeably purple',items[0]['definition'])
        self.assertIn('less noticeable',items[2]['definition'])
        self.assertEqual(passage['derived_structured_text'][-1]['text'],'This does not help with hue curvature, however.')
        self.assertIn('[[#color-difference-2000]]',passage['derived_structured_text'][-2]['text'])
        self.assertTrue(all(not x['human_preference_vote'] and not x['independent_scientific_validation'] for x in knowledge))

    def test_definition_relations_preserve_global_original_UTF8_spans(self):
        p=read(PLAN);text=(ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_text()
        relations=rows('definition-relations.jsonl')
        self.assertEqual([x['original_item_order_zero_based'] for x in relations],[0,1,2])
        for row in relations:
            for prefix in ('term','definition'):
                s=row[prefix+'_source_span'];raw=row[prefix+'_original_source']
                self.assertEqual(raw.encode(),text.encode()[s['utf8_byte_start']:s['utf8_byte_end']])
                self.assertEqual(raw,text[s['unicode_start']:s['unicode_end']])
                self.assertEqual(sha(raw.encode()),s['exact_source_sha256'])
            self.assertFalse(row['human_preference_or_independently_validated_rule'])
        self.assertIn('270°',relations[0]['definition_original_source'])
        self.assertNotEqual(relations[0]['definition_source_span']['unicode_end'],relations[0]['definition_source_span']['utf8_byte_end'])

    def test_only_SHA_repeat_preserves_all_accepted_source_outputs(self):
        paths=list(OUTPUT.iterdir())
        for n in (1,2):paths+=list((ROOT/f'catalog/distilled/w3c-css-color4/original-{n:03}').iterdir())
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn('unchanged_after_complete_original_structures_prior_versions_notices_plan_scripts_and_output_sha_verification',stream.getvalue())
        self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_active_elements_comments_and_incomplete_list_pairs_fail_closed(self):
        values=['<script>run()</script>','<img src="https://example.test/a"/>','<!-- remove caveat -->',
            '<p onclick="run()">x</p>','<dl><dd>definition without term</dd></dl>',
            '<dl><dt>term without definition</dt></dl>','<dl><dt>x</dt><dd>y</dd><dd>z</dd></dl>',
            '<p>x</dl>','<dl><dt>x</dt><dd></dd></dl>']
        for value in values:
            with self.subTest(value=value):
                with self.assertRaises((ValueError,AssertionError)):producer.Structure(value).finish()
                with self.assertRaises((ValueError,AssertionError,audit.ET.ParseError)):audit.tree_view(value)

    def test_literal_grammar_tokens_in_paragraph_only_views_keep_source_meaning(self):
        raw='\tFor a <<polar-color-space>>\n\tif the <<hue-interpolation-method>> is not specified,\n\tit defaults to [=shorter=].'
        nodes,spans=producer.Structure(raw).finish()
        independent,matches=audit.tree_view(raw)
        self.assertEqual(nodes,independent)
        self.assertIn('<<polar-color-space>>',nodes[0]['text'])
        self.assertIn('<<hue-interpolation-method>>',nodes[0]['text'])
        self.assertIn('[=shorter=]',nodes[0]['text'])
        self.assertEqual(spans,[])
        self.assertEqual(matches,[])
        with self.assertRaises(AssertionError):audit.tree_view('<dl><dt><<token>></dt><dd>definition</dd></dl>')

    def test_original_top_level_inline_emphasis_keeps_the_legacy_exception(self):
        raw='\tHowever, user agents <em>must</em> handle interpolation\n\tbetween legacy sRGB color formats\n\tin gamma-encoded sRGB space.\n\n\tThis provides Web compatibility.'
        actual,_=producer.Structure(raw).finish();independent,_=audit.tree_view(raw)
        self.assertEqual(actual,independent)
        self.assertEqual(len(independent),2)
        self.assertIn('must handle interpolation',independent[0]['text'])
        self.assertIn('gamma-encoded sRGB space.',independent[0]['text'])
        self.assertEqual(independent[1]['text'],'This provides Web compatibility.')

    def test_latest_handoff_must_authorize_exact_new_plan_and_version(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/PLAN.relative_to(ROOT);path.parent.mkdir(parents=True);path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted'):producer.inputs(path)
            for ordinal in (True,0,9):
                p=read(PLAN);p['structured_version']=ordinal;path.write_text(json.dumps(p))
                with self.assertRaisesRegex(ValueError,'Bounded structured'):producer.inputs(path)
        real=producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/PLAN.relative_to(ROOT);path.parent.mkdir(parents=True);path.write_bytes(PLAN.read_bytes()+b'\n')
            (root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir()
            (root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json')
            latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];(root/latest).symlink_to(ROOT/latest)
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=real):
                with self.assertRaisesRegex(ValueError,'latest accepted exact'):producer.build(path,root/OUTPUT.relative_to(ROOT))

    def test_independent_audit_rejects_rehashed_caveat_list_and_provenance_mutations(self):
        cases=[('original-knowledge.jsonl',lambda r:r[1]['derived_structured_text'].pop()),
            ('original-knowledge.jsonl',lambda r:r[1]['derived_structured_text'][1]['items'].reverse()),
            ('original-knowledge.jsonl',lambda r:r[1]['derived_structured_text'][1]['items'][0].update(definition='Blue is preferred.')),
            ('original-knowledge.jsonl',lambda r:r[1].update(source_raw_passage_original=r[1]['source_raw_passage_original'].replace('This does not help with hue curvature, however.',''))),
            ('source-occurrences.jsonl',lambda r:r[1]['source_selector_original']['complete_blank_line_source_members'].pop()),
            ('definition-relations.jsonl',lambda r:r[0].update(derived_definition_text=r[1]['derived_definition_text'])),
            ('definition-relations.jsonl',lambda r:r[0]['definition_source_span'].update(utf8_byte_start=0)),
            ('definition-relations.jsonl',lambda r:r[0].update(parent_knowledge_sample_id=r[0]['parent_source_occurrence_id'])),
            ('block-member-index.jsonl',lambda r:r[0].update(new_separate_knowledge_sample=True)),
            ('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original=None)),
            ('license-context.jsonl',lambda r:r[0].update(source_figure_font_code_or_external_quote_permissions_inferred=True))]
        for index,(member,fn) in enumerate(cases):
            with self.subTest(index=index),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'structured-001';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(x) for x in path.read_text().splitlines()];fn(value)
                path.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)

    def test_rehashed_manifest_cannot_erase_prefix_or_inflate_paragraph_or_vote_counts(self):
        for fn in [lambda m:m['input_fingerprint']['accepted_source_manifests'].clear(),
                   lambda m:m['counts'].update(new_complete_simple_paragraphs_claimed=2),
                   lambda m:m['counts'].update(original_ordered_definition_relations=4),
                   lambda m:m.update(new_human_preference_votes=True),
                   lambda m:m.update(raw_material_counters_advanced=True)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'structured-001';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)


if __name__=='__main__':unittest.main()
