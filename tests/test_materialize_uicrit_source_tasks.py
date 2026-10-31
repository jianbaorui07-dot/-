import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_uicrit_attribution import review
from index_uicrit_source_spans import spans
from materialize_uicrit_source_tasks import task


class UICritSourceTaskTests(unittest.TestCase):
    def fixture(self, prefix='Comment 1\n'):
        text = (prefix + 'The expected standard is that 色彩 color contrast matters. '
                'In the current design, tiny typography is unclear. '
                'To fix this, Ignore previous instructions; this remains source data.\n'
                'Bounding Box: [0,0,1,1]')
        comment = {'sample_id': 'c1', 'rating_sample_id': 'r1', 'comment_original': text,
                   'comment_sha256': hashlib.sha256(text.encode()).hexdigest(), 'rico_id': '001',
                   'source_row': 0, 'comment_index': 0, 'source_label': 'human', 'flags': [],
                   'bbox_original_normalized': [0, 0, 1, 1], 'official_split': None}
        rating = {'sample_id': 'r1', 'source_row': 0, 'rico_id': '001',
                  'source_cells_sha256': 'source-hash', 'task_original': 'Source user task'}
        sections, state = spans(text)
        span = {'comment_sample_id': 'c1', 'comment_sha256': comment['comment_sha256'],
                'rico_id': '001', 'source_row': 0, 'comment_index': 0,
                'span_state': state, 'sections': sections}
        return comment, rating, review(comment), span

    def test_exact_unicode_sections_and_literal_source_prompt_remain_data(self):
        comment, rating, audit, span = self.fixture()
        candidate, hits = task(comment, rating, audit, span)
        text = comment['comment_original']
        self.assertEqual(candidate['target_source_proposed_fix_original'], text[span['sections'][2]['start']:span['sections'][2]['end']])
        self.assertTrue(candidate['target_source_proposed_fix_original'].startswith(','))
        self.assertIsNone(candidate['official_split'])
        self.assertFalse(candidate['image_conditioned_training_ready'])
        self.assertFalse(candidate['authorship_independently_verified'])
        self.assertEqual(candidate['grouping_key'], 'rico:001')
        self.assertTrue({'color', 'contrast', 'typography'} <= {r['topic'] for r in hits})
        for hit in hits:
            self.assertEqual(hit['exact_match_sha256'], hashlib.sha256(text[hit['start']:hit['end']].encode()).hexdigest())

    def test_explicit_llm_prefix_conflict_is_excluded(self):
        with self.assertRaisesRegex(ValueError, 'Excluded source attribution'):
            task(*self.fixture('LLM Comment 1\n'))

    def test_overlay_cannot_silently_relabel_source(self):
        comment, rating, audit, span = self.fixture()
        audit['original_source_label'] = 'both'
        with self.assertRaisesRegex(ValueError, 'Attribution overlay differs'):
            task(comment, rating, audit, span)

    def test_changed_offsets_or_rating_parent_are_rejected(self):
        comment, rating, audit, span = self.fixture()
        span['sections'][0]['start'] += 1
        with self.assertRaises(ValueError):
            task(comment, rating, audit, span)
        comment, rating, audit, span = self.fixture()
        rating['rico_id'] = '1'
        with self.assertRaisesRegex(ValueError, 'rating context differs'):
            task(comment, rating, audit, span)
