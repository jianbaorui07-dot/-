"""Actual Lab/Oklab paragraphs, immutable prefix and negative increment boundaries."""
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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_color_increment as producer
import validate_w3c_css_color_increment as audit

PLAN=ROOT/'intake/discovery/20261102-w3c-css-color4-original-002-plan.json'
OUTPUT=ROOT/'catalog/distilled/w3c-css-color4/original-002'
BASE=ROOT/'catalog/distilled/w3c-css-color4/original-001'


def read(path):return json.loads(path.read_bytes())
def sha(raw):return hashlib.sha256(raw).hexdigest()


class IncrementTests(unittest.TestCase):
    def test_independent_actual_source_and_all_accepted_original_versions(self):
        v=audit.validate(OUTPUT)
        self.assertEqual(v['counts_checked']['new_unique_original_knowledge_samples'],15)
        self.assertEqual(v['cumulative_CSS_original_paragraphs'],32)
        self.assertEqual(v['accepted_original_versions_independently_audited'],1)
        self.assertTrue(v['latest_preceding_iteration_authorizes_exact_current_plan'])
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_original_numeric_ranges_references_informative_status_and_no_votes(self):
        rows=[json.loads(x) for x in (OUTPUT/'original-knowledge.jsonl').read_text().splitlines()]
        texts=[x['derived_plain_text'] for x in rows]
        self.assertTrue(any('100% means an L value of 100, not 1.0.' in x for x in texts))
        self.assertTrue(any('100% means an L value of 1.0.' in x for x in texts))
        self.assertTrue(any('[[!CIELAB]]' in x for x in texts))
        self.assertTrue(any('[=D50=]' in x for x in texts))
        self.assertTrue(any('[=D65=]' in x for x in texts))
        self.assertTrue(all(not x['human_preference_vote'] and not x['independent_scientific_validation'] for x in rows))
        contexts=[json.loads(x) for x in (OUTPUT/'document-contexts.jsonl').read_text().splitlines()]
        self.assertEqual(sum(x['section_id_original']=='cie-lab' for x in contexts),7)
        self.assertEqual(sum(x['section_id_original']=='ok-lab' for x in contexts),8)
        self.assertTrue(all(x['section_informative_marker_original']=='This section is not normative.' and x['document_status_original']=='ED' for x in contexts))

    def test_exact_text_identity_is_disjoint_from_accepted_first_version(self):
        def identities(folder):return {json.loads(x)['source_raw_block_sha256'] for x in (folder/'original-knowledge.jsonl').read_text().splitlines()}
        self.assertFalse(identities(BASE)&identities(OUTPUT))
        self.assertEqual(len(identities(BASE)|identities(OUTPUT)),32)
        self.assertEqual((OUTPUT/'LICENSE-NOTICE.txt').read_bytes(),(BASE/'LICENSE-NOTICE.txt').read_bytes())
        self.assertEqual((OUTPUT/'license-context.jsonl').read_bytes(),(BASE/'license-context.jsonl').read_bytes())

    def test_sha_only_repeat_keeps_all_old_and_current_bytes_and_times(self):
        paths=list(BASE.iterdir())+list(OUTPUT.iterdir())
        paths += [ROOT/'scripts'/x for x in ['distill_w3c_css_color_original.py','validate_w3c_css_color_original.py','distill_w3c_css_color_increment.py','validate_w3c_css_color_increment.py']]
        before={p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths}
        with contextlib.redirect_stdout(io.StringIO()) as captured:producer.build(PLAN,OUTPUT)
        self.assertIn('unchanged_after_complete_fixed_source_prior_versions_grant_plan_scripts_and_output_sha_verification',captured.getvalue())
        self.assertEqual(before,{p:(sha(p.read_bytes()),p.stat().st_mtime_ns) for p in paths})

    def test_source_scope_version_prefix_and_boundaries_fail_closed(self):
        mutations=[lambda p:p.update(increment_ordinal=True),lambda p:p.update(increment_ordinal=17),
            lambda p:p.update(previous_original_version_manifests=[]),
            lambda p:p.update(previous_original_version_manifests=p['previous_original_version_manifests']*2),
            lambda p:p.update(data_license='MIT'),lambda p:p.update(maximum_new_download_bytes=1),
            lambda p:p.update(execution_anchor_manifest_sha256='0'*64),
            lambda p:p['selected_complete_original_paragraphs'][0].update(source_start_line=1),
            lambda p:p['selected_complete_original_paragraphs'][0].update(unicode_start=p['selected_complete_original_paragraphs'][0]['unicode_start']+1),
            lambda p:p['selected_complete_original_paragraphs'][0].update(section_informative_marker_original=None),
            lambda p:p['source_scope_boundaries'].update(all_selected_sections_informative=False),
            lambda p:p['selected_complete_original_paragraphs'].append(copy.deepcopy(p['selected_complete_original_paragraphs'][0]))]
        for i,fn in enumerate(mutations):
            with self.subTest(i=i),tempfile.TemporaryDirectory() as folder:
                p=read(PLAN);fn(p);path=Path(folder)/'plan.json';path.write_text(json.dumps(p))
                with self.assertRaises((ValueError,KeyError)):producer.inputs(path)

    def test_new_work_requires_latest_handoff_exact_plan_sha(self):
        real_inputs=producer.inputs(PLAN)
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);p=root/PLAN.relative_to(ROOT);p.parent.mkdir(parents=True);p.write_bytes(PLAN.read_bytes()+b'\n')
            (root/'scripts').symlink_to(ROOT/'scripts',target_is_directory=True)
            catalog=root/'catalog';catalog.mkdir();(catalog/'handoff-20261026.json').symlink_to(ROOT/'catalog/handoff-20261026.json')
            latest=read(ROOT/'catalog/handoff-20261026.json')['latest_iteration'];(root/latest).symlink_to(ROOT/latest)
            with patch.object(producer,'ROOT',root),patch.object(producer,'inputs',return_value=real_inputs):
                with self.assertRaisesRegex(ValueError,'latest accepted handoff'):producer.build(p,root/OUTPUT.relative_to(ROOT))

    def test_independent_audit_rejects_rehashed_semantic_payload_mutations(self):
        cases=[('original-knowledge.jsonl',lambda r:r[0].update(derived_plain_text=r[0]['derived_plain_text'].replace('1976','1975'))),
            ('original-knowledge.jsonl',lambda r:r[0].update(source_raw_block_original=r[0]['source_raw_block_original'].lstrip())),
            ('original-knowledge.jsonl',lambda r:r[0].update(universal_aesthetic_rule=True)),
            ('source-occurrences.jsonl',lambda r:r[0]['source_selector_original'].update(utf8_byte_end=0)),
            ('source-occurrences.jsonl',lambda r:r[0].update(knowledge_sample_id=r[1]['knowledge_sample_id'])),
            ('document-contexts.jsonl',lambda r:r[0].update(section_informative_marker_original=None)),
            ('document-contexts.jsonl',lambda r:r[0].update(per_paragraph_human_authorship_or_scientific_approval_verified=True)),
            ('topic-index.jsonl',lambda r:r.append(copy.deepcopy(r[0]))),
            ('license-context.jsonl',lambda r:r[0].update(repository_original_notice_text='MIT'))]
        for i,(member,fn) in enumerate(cases):
            with self.subTest(i=i),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'original-002';shutil.copytree(OUTPUT,out);path=out/member
                rows=[json.loads(x) for x in path.read_text().splitlines()];fn(rows);path.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
                m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,KeyError,ValueError)):audit.validate(out)

    def test_rehashed_manifest_cannot_hide_a_missing_prefix_or_fake_counts(self):
        for fn in [lambda m:m['input_fingerprint']['previous_original_manifests'].clear(),
                   lambda m:m.update(cumulative_CSS_original_paragraphs=33),
                   lambda m:m.update(new_independent_source_candidates=1),
                   lambda m:m.update(new_human_preference_votes=True),
                   lambda m:m['counts'].update(exact_prior_text_matches=False)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'original-002';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m)
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((AssertionError,KeyError,ValueError)):audit.validate(out)


if __name__=='__main__':unittest.main()
