"""Real layout paragraphs, inherited markers, entities, source order and rejection cases."""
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
import distill_w3c_css_grid_original as producer
import validate_w3c_css_grid_original as audit

PLAN=ROOT/'intake/discovery/20261102-w3c-css-grid1-original-001-plan.json'
OUTPUT=ROOT/'catalog/distilled/w3c-css-grid1/original-001'


def read(path):return json.loads(path.read_bytes())
def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(name):return [json.loads(x) for x in (OUTPUT/name).read_text().splitlines()]


class GridOriginalTests(unittest.TestCase):
    def test_actual_fixed_document_and_all_existing_original_knowledge(self):
        v=audit.validate(OUTPUT)
        self.assertEqual(v['counts_checked']['new_unique_original_Grid_knowledge_samples'],10)
        self.assertEqual(v['counts_checked']['original_raw_paragraph_bytes'],3724)
        self.assertEqual(v['all_prior_original_knowledge_files_verified'],90)
        self.assertEqual(v['all_prior_original_knowledge_records_verified'],2069)
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_original_entities_and_status_are_not_inherited_from_colour_draft(self):
        knowledge=rows('original-knowledge.jsonl');contexts=rows('document-contexts.jsonl')
        self.assertTrue(any('&ndash;' in x['source_raw_block_original'] and '–' in x['derived_plain_text'] for x in knowledge))
        self.assertTrue(all(c['document_status_original']=='CRD' and c['work_status_original']=='Testing' for c in contexts))
        self.assertTrue(all(c['section_informative_marker_original']=='This section is not normative.' for c in contexts))
        self.assertTrue(all(len(c['document_editor_lines_original'])==6 for c in contexts))
        self.assertTrue(all(not c['per_paragraph_human_authorship_or_formal_approval_verified'] for c in contexts))
        self.assertTrue(all(not k['source_instructions_executed'] and not k['human_preference_vote'] for k in knowledge))

    def test_both_complete_source_order_and_accessibility_caveats_are_kept(self):
        texts=[x['derived_plain_text'] for x in rows('original-knowledge.jsonl')]
        note=[s for s in texts if s.startswith('Note: The reordering capabilities')]
        advice=[s for s in texts if s.startswith('Advisement: Grid item placement')]
        self.assertEqual(len(note),1);self.assertEqual(len(advice),1)
        self.assertIn('only the visual rendering',note[0]);self.assertIn('speech order and navigation',note[0])
        self.assertIn('linear models such as speech and sequential navigation',note[0])
        self.assertIn('must not be used as a substitute for correct source ordering',advice[0])
        self.assertTrue(advice[0].endswith('as that can ruin the accessibility of the document.'))

    def test_complete_raw_blocks_have_exact_global_UTF8_and_line_provenance(self):
        p=read(PLAN);raw=(ROOT/p['cache']/p['source_document']['git_blob_sha']).read_bytes();text=raw.decode()
        knowledge=rows('original-knowledge.jsonl');occurrences=rows('source-occurrences.jsonl')
        for k,o in zip(knowledge,occurrences):
            s=o['source_selector_original']
            self.assertEqual(k['source_raw_block_original'].encode(),raw[s['utf8_byte_start']:s['utf8_byte_end']])
            self.assertEqual(k['source_raw_block_original'],text[s['unicode_start']:s['unicode_end']])
            self.assertEqual(text.count('\n',0,s['unicode_start'])+1,s['source_start_line'])
            self.assertEqual(text.count('\n',0,s['unicode_end'])+1,s['source_end_line'])
            self.assertNotIn('\n\n',k['source_raw_block_original'])
            self.assertEqual(sha(k['source_raw_block_original'].encode()),s['source_raw_block_sha256'])

    def test_complete_notices_and_standalone_format_are_distributable(self):
        p=read(PLAN);notice=(ROOT/p['full_notice']['cache']).read_bytes();raw=(OUTPUT/'LICENSE-NOTICE.txt').read_bytes()
        self.assertTrue(raw.endswith(notice));self.assertIn(b'CSS Grid Layout Module Level 1',raw)
        self.assertIn(b'Status: CRD',raw);self.assertIn(b'Derivative changes:',raw)
        self.assertFalse(raw.endswith(b'\n\n'));self.assertTrue(all(line==line.rstrip() for line in raw.splitlines()))
        license_row=rows('license-context.jsonl')[0];e=p['shared_git_document_licence_evidence']['LICENSE.md']
        self.assertEqual(license_row['repository_original_notice_text'].encode(),(ROOT/e['cache']/e['git_blob_sha']).read_bytes())
        self.assertFalse(license_row['source_images_fonts_external_quotes_or_program_permissions_inferred'])

    def test_SHA_repeat_preserves_all_current_prior_and_anchor_bytes_and_times(self):
        p=read(PLAN);scope=read(ROOT/p['prior_original_knowledge_scope']);paths=list(OUTPUT.iterdir())
        paths+=[ROOT/name for name in scope['files']]
        for name in p['accepted_CSS_original_knowledge_manifests']:paths+=list((ROOT/name).parent.iterdir())
        paths+=list((ROOT/p['execution_anchor_manifest']).parent.iterdir());paths.append(ROOT/p['cache']/p['source_document']['git_blob_sha'])
        before={path:(sha(path.read_bytes()),path.stat().st_mtime_ns) for path in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn('unchanged_after_complete_Grid_source_shared_grant_prior_text_versions_anchor_plan_scripts_and_output_sha_verification',stream.getvalue())
        self.assertEqual(before,{path:(sha(path.read_bytes()),path.stat().st_mtime_ns) for path in paths})

    def test_plan_version_and_exact_latest_handoff_gates_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'Exact accepted'):producer.inputs(path)
            for n in (True,0,9):
                value=read(PLAN);value['original_version']=n;path.write_text(json.dumps(value))
                with self.assertRaisesRegex(ValueError,'Bounded Grid'):producer.inputs(path)
        verified_inputs=producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/PLAN.relative_to(ROOT);path.parent.mkdir(parents=True);path.write_bytes(PLAN.read_bytes()+b'\n')
            (root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True);(root/'catalog').mkdir()
            (root/'catalog/handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json');latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];(root/latest).symlink_to(ROOT/latest)
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=verified_inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted exact'):producer.build(path,root/OUTPUT.relative_to(ROOT))

    def test_rehashed_payload_cannot_rewrite_entities_drop_caveats_or_forge_status(self):
        def drop_advice(r):
            r[:]=[x for x in r if not x['derived_plain_text'].startswith('Advisement:')]
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(source_raw_block_original=r[0]['source_raw_block_original'].replace('&ndash;','–'))),
            ('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text']+' Grid is always preferable.')),
            ('original-knowledge.jsonl',drop_advice),
            ('original-knowledge.jsonl',lambda r:r[0].update(human_preference_vote=True)),
            ('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_start=0)),
            ('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(source_end_line=1)),
            ('source-occurrences.jsonl',lambda r:r[0].update(knowledge_sample_id=r[1]['knowledge_sample_id'])),
            ('document-contexts.jsonl',lambda r:r[0].update(document_status_original='ED')),
            ('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original=None)),
            ('document-contexts.jsonl',lambda r:r[0].update(per_paragraph_human_authorship_or_formal_approval_verified=True)),
            ('topic-index.jsonl',lambda r:r[0]['derived_text_literal_matches'][0].update(exact_match_original='perfect composition')),
            ('license-context.jsonl',lambda r:r[0].update(document_data_licence='MIT'))]
        for index,(member,fn) in enumerate(cases):
            with self.subTest(index=index),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'original-001';shutil.copytree(OUTPUT,out);path=out/member;value=[json.loads(x) for x in path.read_text().splitlines()];fn(value)
                path.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in value));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)

    def test_manifest_cannot_inflate_sources_originals_votes_or_native_counts(self):
        for fn in [lambda m:m['counts'].update(new_unique_original_Grid_knowledge_samples=11),
                   lambda m:m['counts'].update(exact_prior_raw_or_rendered_text_matches=False),
                   lambda m:m.update(new_document_source_candidates=1),
                   lambda m:m.update(new_original_images_archived=10),
                   lambda m:m.update(new_human_preference_votes=10),
                   lambda m:m['input_fingerprint']['accepted_additional_original_knowledge_manifests'].clear()]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'original-001';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)


if __name__=='__main__':unittest.main()
