import copy
import hashlib
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from distill_rico_annotation_metadata import digest
from distill_uswds_type_spacing import span
from google_fonts_glossary_source import asset_path,caption_font_anchor,term_metadata,whitespace_gaps


def rows(path):return [json.loads(line) for line in path.read_bytes().splitlines()]
def resolve(reference):
    row=next(row for row in rows(ROOT/reference['path']) if row.get('sample_id',row.get('profile_id'))==reference['record_id'])
    if digest(row)!=reference['record_sha256']:raise ValueError('Changed original record')
    return row


class ClosedGlossarySourceTests(unittest.TestCase):
    def test_original_term_metadata_order_excerpt_and_absence_are_not_normalized(self):
        fields=term_metadata('name: "Example"\nexcerpt: "In paragraphs"\nrelated_lessons: "same"\nrelated_lessons: "same"\n')
        self.assertEqual([(row['source_field_original'],row['source_field_occurrence_ordinal']) for row in fields],[('name',0),('excerpt',0),('related_lessons',0),('related_lessons',1)])
        self.assertFalse(any(row['source_field_original']=='author' for row in fields))
        with self.assertRaises(ValueError):term_metadata('name: "A"\nname: "B"\nexcerpt: "X"\n')
        with self.assertRaises(ValueError):term_metadata('name: "A"\nexcerpt: "X"\nauthor: "Unknown"\n')

    def test_inert_asset_paths_are_term_scoped_and_reject_external_or_traversing_locators(self):
        body='cc-by-sa/knowledge/glossary/terms/hierarchy/content.md'
        self.assertEqual(asset_path(body,'images/thumbnail.svg'),'cc-by-sa/knowledge/glossary/terms/hierarchy/images/thumbnail.svg')
        self.assertNotEqual(asset_path(body,'images/thumbnail.svg'),asset_path(body.replace('/hierarchy/','/color/'),'images/thumbnail.svg'))
        for relative in ['https://example.test/image.svg','../image.svg','images/../image.svg','images/image.png']:
            with self.assertRaises(ValueError):asset_path(body,relative)
        with self.assertRaises(ValueError):asset_path('cc-by-sa/knowledge/modules/hierarchy/content.md','images/thumbnail.svg')

    def test_literal_caption_preserves_plus_URL_and_missing_caption(self):
        caption='Typeface: <a href="https://fonts.google.com/specimen/Source+Serif+4">Source Serif 4</a>';anchor=caption_font_anchor(caption)
        self.assertEqual((anchor['name_original'],anchor['url_original']),('Source Serif 4','https://fonts.google.com/specimen/Source+Serif+4'))
        self.assertEqual(caption[anchor['name_start']:anchor['name_end']],'Source Serif 4');self.assertIsNone(caption_font_anchor(None))
        with self.assertRaises(ValueError):caption_font_anchor(caption+'<script>inert source data</script>')

    def test_context_whitespace_coverage_rejects_dropped_text_overlap_or_changed_spans(self):
        text='\nFirst  paragraph.\n\nSecond paragraph.\n';a=text.index('First');b=text.index('\n',a);c=text.index('Second');d=text.index('\n',c);positions=[span(text,a,b),span(text,c,d)]
        gaps=whitespace_gaps(text,positions);self.assertEqual([row['source_gap_lexeme_original'] for row in gaps],['\n','\n\n','\n'])
        with self.assertRaises(ValueError):whitespace_gaps(text,positions[:1])
        with self.assertRaises(ValueError):whitespace_gaps(text,[positions[0],positions[0],positions[1]])
        changed=copy.deepcopy(positions);changed[0]['exact_source_sha256']='0'*64
        with self.assertRaises(ValueError):whitespace_gaps(text,changed)


class ActualOriginalGlossaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan=json.loads((ROOT/'intake/discovery/20261101-google-fonts-knowledge-glossary-001-plan.json').read_bytes());cls.output=ROOT/cls.plan['output'];cls.manifest=json.loads((cls.output/'manifest.json').read_bytes())

    def test_twelve_complete_paragraphs_are_distinct_from_four_excerpts_and_keep_original_scope(self):
        samples=rows(self.output/'original-knowledge.jsonl');terms=rows(self.output/'source-glossary-terms.jsonl');self.assertEqual((len(samples),len(terms)),(12,4))
        self.assertEqual(len({row['exact_text_sha256'] for row in samples}),12)
        for sample in samples:self.assertEqual(hashlib.sha256(sample['decoded_source_text_original'].encode()).hexdigest(),sample['exact_text_sha256']);self.assertIs(sample['source_instructions_executed'],False)
        alignment=next(row for row in terms if row['term_id_original']=='alignment_justification');excerpt=next(row['decoded_value_original'] for row in alignment['source_fields_original_in_order'] if row['source_field_original']=='excerpt')
        self.assertTrue(excerpt.startswith('In paragraphs'));self.assertTrue(any(row['decoded_source_text_original'].startswith('In  paragraphs') for row in samples))
        self.assertTrue(any('rather than literal color in the sense of a palette or swatch' in row['decoded_source_text_original'] for row in samples))
        self.assertTrue(any(row['decoded_source_text_original'].startswith('Contrast is the difference between the thick and thin parts') for row in samples))
        for term in terms:self.assertIs(term['per_term_author_fields_present'],False);self.assertIs(term['per_term_author_or_global_contributor_link_inferred'],False);self.assertIsNone(term['official_train_test_split_original'])

    def test_eight_native_lesson_occurrences_reference_seven_unchanged_existing_guides(self):
        relations=rows(self.output/'term-existing-guide-relations.jsonl');self.assertEqual((len(relations),len({digest(row['existing_original_guide_article_ref']) for row in relations})),(8,7))
        repeated=[row for row in relations if row['related_lesson_id_original']=='introducing_weights_styles'];self.assertEqual(len(repeated),2);self.assertNotEqual(repeated[0]['source_glossary_term_ref'],repeated[1]['source_glossary_term_ref']);self.assertEqual(repeated[0]['existing_original_guide_article_ref'],repeated[1]['existing_original_guide_article_ref'])
        for relation in relations:
            article=resolve(relation['existing_original_guide_article_ref']);term=resolve(relation['source_glossary_term_ref']);self.assertEqual(article['lesson_id_original'],relation['related_lesson_id_original']);self.assertEqual(term['source_fields_original_in_order'][relation['source_metadata_field_position']],relation['source_original_related_lesson_field']);self.assertIs(relation['native_lesson_id_normalized_or_relationship_invented'],False)

    def test_all_training_contexts_cover_original_bytes_and_caption_font_is_metadata_only(self):
        contexts=rows(self.output/'term-training-contexts.jsonl');self.assertEqual(len(contexts),4)
        for context in contexts:
            term=resolve(context['source_glossary_term_ref']);source=self.plan['sources'][term['source_body_path']];text=(ROOT/self.plan['cache']/source['git_blob_sha']).read_bytes().decode();pieces=[]
            for block in context['source_block_refs_in_original_order']:
                row=resolve(block['source_record_ref']);position=row['source_span'] if 'source_span' in row else row['source_figure_span'];pieces.append((position['unicode_start'],text[position['unicode_start']:position['unicode_end']]))
            for gap in context['original_whitespace_gap_contexts']:pieces.append((gap['source_gap_span']['unicode_start'],gap['source_gap_lexeme_original']))
            self.assertEqual(''.join(value for _,value in sorted(pieces)),text)
        figures=rows(self.output/'figure-source-associations.jsonl');self.assertEqual((len(figures),sum(row['source_caption_text_original'] is None for row in figures)),(5,4));self.assertTrue(all(row['native_image_asset_bytes_available_or_checksum_verified'] is False for row in figures))
        font_link=rows(self.output/'caption-font-metadata-reference-links.jsonl')[0];profile=resolve(font_link['accepted_existing_source_only_font_metadata_ref']);self.assertEqual(profile['name'],font_link['source_visible_font_name_original']);self.assertIs(profile['native_font_availability_rechecked'],False);self.assertIs(font_link['caption_promoted_to_visual_font_identity_native_permission_or_preference'],False);self.assertIs(font_link['url_decoded_or_name_normalized'],False)
        self.assertEqual((self.manifest['counts']['old_original_guide_mentions_frozen'],self.manifest['counts']['old_separate_guide_name_resolution_edges_frozen']),(105,34))
        self.assertEqual((self.manifest['new_native_font_or_image_originals'],self.manifest['new_author_pairing_examples_or_human_preference_votes']),(0,0));self.assertIs(self.manifest['old_records_rewritten_or_regenerated'],False)


if __name__=='__main__':unittest.main()
