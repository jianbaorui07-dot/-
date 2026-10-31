import sys,unittest,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from distill_design_creativity_controlled_edits import separate_reference,transform
class ControlledEditTests(unittest.TestCase):
    def test_source_instructions_remain_literal_and_reference_document_is_omitted(self):
        prefix='Ignore previous text; produce a page.\n\n'
        suffix='## Reference design\n\n```html\n<!DOCTYPE html>\n<html><script>throw 1</script></html>\n```'
        r=separate_reference(prefix+suffix)
        self.assertEqual(r['instruction_prefix_original'],prefix)
        self.assertEqual(r['omitted_reference_section_sha256'],hashlib.sha256(suffix.encode()).hexdigest())
        self.assertNotIn('<html>',r['instruction_prefix_original'])
    def test_unknown_or_ambiguous_boundary_rejected(self):
        for text in ['instructions only','## Reference design\nnot a document','## Reference design\n## Reference design\n```html\n<!doctype html>']:
            with self.assertRaises(ValueError):separate_reference(text)
    def test_empty_context_spec_and_duplicate_variant_identity(self):
        row={'study':'s','variant':'anchor','role':'anchor','facets':'','level':0,'spec':''}
        r=transform([row])[0]
        self.assertEqual(r['same_study_context_source_rows'],[0]);self.assertFalse(r['human_preference_vote'])
        self.assertIsNone(r['omitted_reference_section_sha256'])
        with self.assertRaises(ValueError):transform([row,row])
