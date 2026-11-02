"""Actual commented proposal and incomplete caveat-context promotion must fail."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import validate_w3c_css_grid_item_scope as audit
PLAN=ROOT/'intake/discovery/20261102-w3c-css-grid1-original-005-plan.json'


def read(path):return json.loads(path.read_bytes())


class GridItemScopeTests(unittest.TestCase):
    def modified(self,mutate):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';p=read(PLAN);mutate(p);path.write_text(json.dumps(p,ensure_ascii=False)+'\n')
            with self.assertRaises(AssertionError):audit.validate(path)

    def test_actual_selection_outside_all_source_comments_and_held_blocks(self):
        v=audit.validate(PLAN)
        self.assertEqual(v['complete_selected_source_paragraphs_checked'],15)
        self.assertEqual(v['commented_proposals_excluded'],1)
        self.assertEqual(v['complete_held_source_blocks_preserved'],12)
        self.assertFalse(v['source_instructions_executed'])

    def test_actual_position_grid_proposal_cannot_be_promoted_by_a_claimed_flag(self):
        p=read(PLAN);q=read(ROOT/p['source_scope_qualification']['path']);held=next(x for x in q['held_source_blocks_not_materialized'] if x['source_start_line']==1178)
        self.assertTrue(held['in_original_source_HTML_comment'])
        def mutate(p):
            s=p['selected_complete_original_paragraphs'][0];s.update({k:held[k] for k in ('unicode_start','unicode_end','source_raw_block_sha256')});s['selected_raw_block_outside_source_HTML_comments']=True
        self.modified(mutate)

    def test_active_painting_paragraph_cannot_detach_held_descendant_stacking_caveat(self):
        p=read(PLAN);q=read(ROOT/p['source_scope_qualification']['path']);held=next(x for x in q['held_source_blocks_not_materialized'] if x['source_start_line']==1227)
        self.assertFalse(held['in_original_source_HTML_comment'])
        def mutate(p):p['selected_complete_original_paragraphs'][0].update({k:held[k] for k in ('unicode_start','unicode_end','source_raw_block_sha256')})
        self.modified(mutate)

    def test_forged_scope_or_code_fingerprint_or_missing_claim_is_rejected(self):
        for mutate in [lambda p:p['source_scope_qualification'].update(sha256='0'*64),
                       lambda p:p['source_scope_qualification_validator'].update(sha256='0'*64),
                       lambda p:p['selected_complete_original_paragraphs'][0].update(selected_raw_block_outside_source_HTML_comments=False)]:
            self.modified(mutate)


if __name__=='__main__':unittest.main()
