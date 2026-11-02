"""Actual formal colours, source-scoped Wada labels and adversarial alias mutations."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import distill_w3c_css_named_colour as producer
import validate_w3c_css_named_colour as audit

PLAN=ROOT/'intake/discovery/20261102-w3c-css-named-colour-metadata-001-plan.json'
OUTPUT=ROOT/'catalog/distilled/w3c-css-color4/named-colour-metadata-001'


def read(path):return json.loads(path.read_bytes())
def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(name):return [json.loads(x) for x in (OUTPUT/name).read_text().splitlines()]


class NamedColourTests(unittest.TestCase):
    def test_actual_formal_source_reuse_and_separate_numeric_scope(self):
        v=audit.validate(OUTPUT);c=v['counts_checked']
        self.assertEqual((c['formal_opaque_named_colour_assertions'],c['unique_exact_formal_sRGB8_values']),(148,139))
        self.assertEqual(c['new_exact_RGB_values_relative_Auric'],0)
        self.assertEqual(c['formal_Auric_exact_name_RGB_reuse_relations'],148)
        self.assertEqual(c['same_folded_name_different_RGB_source_occurrences'],20)
        self.assertTrue(v['independent_event_parser_handles_actual_omitted_cell_closing_tags'])
        self.assertFalse(v['producer_imported_or_executed_by_auditor'])

    def test_aliases_keep_each_formal_name_and_match_old_Auric_identity(self):
        aliases=rows('rgb-aliases.jsonl');names=[set(r['formal_names_original']) for r in aliases]
        self.assertIn({'gray','grey'},names);self.assertIn({'aqua','cyan'},names);self.assertIn({'fuchsia','magenta'},names)
        self.assertEqual(sum(len(v)>1 for v in names),9)
        old=read(PLAN)['prior_colour_scopes']['auric'];auric=[json.loads(x) for x in (ROOT/old['manifest']).parent.joinpath(old['member']).read_text().splitlines()]
        prior={r['source_cells_original']['name']:r for r in auric}
        for row in rows('formal-colour-facts.jsonl'):
            self.assertEqual(row['exact_srgb8_sha256'],prior[row['source_name_original']]['exact_srgb8_sha256'])
        self.assertTrue(all(row['numeric_alias_only_no_name_or_source_identity_merge'] for row in aliases))

    def test_Wada_black_and_CSS_black_remain_distinct_scoped_values(self):
        comparisons=rows('scoped-name-comparisons.jsonl');black=[r for r in comparisons if r['ASCII_folded_label_lookup_only']=='black']
        self.assertEqual(len(black),3)
        self.assertEqual(sum(r['exact_numeric_RGB_equal'] for r in black),1)
        for r in black:
            self.assertEqual(r['formal_rgb8'],[0,0,0])
            if r['prior_source_ref']['scope']!='auric':self.assertEqual(r['prior_rgb8'],[17,19,20])
            self.assertFalse(r['distinct_source_records_merged_by_name']);self.assertFalse(r['human_preference_relation'])
        conflicts=rows('scoped-name-conflicts.jsonl')
        self.assertEqual(sum(r['prior_source_ref']['scope']=='colour-website' for r in conflicts),10)
        self.assertEqual(sum(r['prior_source_ref']['scope']=='colour-dictionary' for r in conflicts),10)

    def test_every_original_cell_and_row_has_exact_global_UTF8_provenance(self):
        p=read(PLAN);text=(ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_text();data=text.encode()
        for row in rows('formal-colour-facts.jsonl'):
            originals={'name':row['source_name_original'],'hex':row['source_hex_original'],**dict(zip(('r','g','b'),row['source_decimal_RGB_tokens_original']))}
            for key,s in row['source_token_spans'].items():
                self.assertEqual(text[s['unicode_start']:s['unicode_end']],originals[key])
                self.assertEqual(data[s['utf8_byte_start']:s['utf8_byte_end']],originals[key].encode())
                self.assertEqual(sha(originals[key].encode()),s['exact_source_sha256'])
            s=row['source_row_span'];self.assertEqual(sha(data[s['utf8_byte_start']:s['utf8_byte_end']]),s['exact_source_sha256'])
            self.assertTrue(text[s['unicode_start']:s['unicode_end']].startswith('<tr>'))
        self.assertNotEqual(rows('formal-colour-facts.jsonl')[0]['source_row_span']['unicode_start'],rows('formal-colour-facts.jsonl')[0]['source_row_span']['utf8_byte_start'])

    def test_unchanged_repeat_keeps_every_prior_colour_and_document_output_byte(self):
        p=read(PLAN);paths=list(OUTPUT.iterdir())
        for entry in p['prior_colour_scopes'].values():paths+=list((ROOT/entry['manifest']).parent.iterdir())
        for mf in p['accepted_CSS_source_passage_manifests']:paths+=list((ROOT/mf).parent.iterdir())
        before={path:(sha(path.read_bytes()),path.stat().st_mtime_ns) for path in paths}
        with contextlib.redirect_stdout(io.StringIO()) as stream:producer.build(PLAN,OUTPUT)
        self.assertIn('unchanged_after_complete_formal_cells_prior_colour_sources_notices_anchor_plan_scripts_and_output_sha_verification',stream.getvalue())
        self.assertEqual(before,{path:(sha(path.read_bytes()),path.stat().st_mtime_ns) for path in paths})

    def test_raw_source_decimal_style_and_plan_anomalies_fail_closed(self):
        p=read(PLAN);text=(ROOT/p['cache']/p['files'][p['document_path']]['git_blob_sha']).read_text()
        for old,new in [('240 248 255','241 248 255'),('background:aliceblue','background:alicered')]:
            changed=text.replace(old,new,1);s=dict(p['source_table_selector']);a=changed.index('<table class="named-color-table"');b=changed.index('</table>',a)+8
            s.update(unicode_start=a,unicode_end=b,utf8_byte_start=len(changed[:a].encode()),utf8_byte_end=len(changed[:b].encode()),source_raw_table_sha256=sha(changed[a:b].encode()))
            with self.assertRaises(ValueError):producer.parse_table(changed,s)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_bytes(PLAN.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'exact accepted'):producer.inputs(path)
        with self.assertRaises(ValueError):producer.prior_cells('auric',{'source_cells_original':{'name':'black'},'rgb8_from_source_literal':[False,0,0]})

    def test_full_separate_notices_and_attributions_remain_visible(self):
        p=read(PLAN);notice=(ROOT/p['full_notice']['cache']).read_bytes();self.assertTrue((OUTPUT/'LICENSE-NOTICE.txt').read_bytes().endswith(notice))
        context=rows('license-context.jsonl');self.assertEqual(len(context),4)
        self.assertEqual([r['license_original'] for r in context],['W3C Software and Document License (2023)','CC-BY-4.0','CC-BY-4.0','MIT'])
        self.assertTrue(all(r.get('relicensed_by_W3C_document_grant') is False for r in context[1:]))
        self.assertIn('Permission is hereby granted',context[-1]['full_original_MIT_notice_text'])
        self.assertIn('Auric Artisan',(OUTPUT/'UPSTREAM-ATTRIBUTIONS.txt').read_text())
        self.assertIn('Sanzo Wada',(OUTPUT/'UPSTREAM-ATTRIBUTIONS.txt').read_text())
        for path in OUTPUT.glob('*.txt'):
            raw=path.read_bytes();self.assertTrue(raw.endswith(b'\n'));self.assertFalse(raw.endswith(b'\n\n'))
            self.assertTrue(all(line==line.rstrip() for line in raw.splitlines()))

    def test_independent_audit_rejects_rehashed_cell_alias_link_scope_and_licence_mutations(self):
        cases=[('formal-colour-facts.jsonl',lambda r:r[0]['rgb8_from_original_decimal_cells'].__setitem__(0,241)),
            ('formal-colour-facts.jsonl',lambda r:r[0]['source_token_spans']['name'].update(utf8_byte_start=0)),
            ('formal-colour-facts.jsonl',lambda r:r[0].update(source_row_zero_based=False)),
            ('formal-colour-facts.jsonl',lambda r:r[0].update(swatch_styles_or_source_programs_executed=True)),
            ('formal-colour-facts.jsonl',lambda r:r.reverse()),
            ('rgb-aliases.jsonl',lambda r:r[0]['formal_names_original'].append('near-black')),
            ('rgb-aliases.jsonl',lambda r:r[0]['rgb8'].__setitem__(0,False)),
            ('prior-rgb-links.jsonl',lambda r:r[0]['exact_prior_source_refs'].clear()),
            ('scoped-name-comparisons.jsonl',lambda r:r[0].update(distinct_source_records_merged_by_name=True)),
            ('scoped-name-comparisons.jsonl',lambda r:r[-1].update(exact_numeric_RGB_equal=True,different_RGB_with_same_folded_label=False)),
            ('scoped-name-conflicts.jsonl',lambda r:r.pop()),
            ('license-context.jsonl',lambda r:r[-1].update(license_original='W3C Software and Document License (2023)')),
            ('license-context.jsonl',lambda r:r[-1].pop('full_original_MIT_notice_text'))]
        for i,(member,fn) in enumerate(cases):
            with self.subTest(i=i),tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'named-001';shutil.copytree(OUTPUT,out);path=out/member;values=[json.loads(x) for x in path.read_text().splitlines()];fn(values)
                path.write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in values));m=read(out/'manifest.json')
                for e in m['outputs']:
                    if e['path']==member:e.update(bytes=path.stat().st_size,sha256=sha(path.read_bytes()))
                (out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)

    def test_manifest_cannot_inflate_new_RGB_sources_or_preference_counts(self):
        for fn in [lambda m:m['counts'].update(new_exact_RGB_values_relative_Auric=139),
                   lambda m:m['counts'].update(new_exact_RGB_values_relative_Auric=False),
                   lambda m:m.update(new_independent_source_candidates=1),
                   lambda m:m.update(new_human_preference_votes=148),
                   lambda m:m['input_fingerprint']['prior_colour_manifests'].clear()]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)/'named-001';shutil.copytree(OUTPUT,out);m=read(out/'manifest.json');fn(m);(out/'manifest.json').write_text(json.dumps(m)+'\n')
                with self.assertRaises((ValueError,AssertionError,KeyError)):audit.validate(out)


if __name__=='__main__':unittest.main()
