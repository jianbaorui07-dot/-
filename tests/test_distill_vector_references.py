import copy
import hashlib
import io
import json
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from distill_vector_references import fluent_groups, prepare, read_payloads, svg_facts


class VectorReferencesTest(unittest.TestCase):
    def material_record(self, path, data, role='vector'):
        digest = hashlib.sha256(data).hexdigest()
        return {'source': 'fluent-icons', 'source_record_id': path,
                'source_url': 'https://github.com/microsoft/fluentui-system-icons', 'license': 'MIT',
                'assets': [{'source_path': path, 'sha256': digest, 'source_sha256': digest,
                            'bytes': len(data), 'source_bytes': len(data), 'role': role}]}, {digest: data}

    def test_preserves_root_units_and_flags_without_fetching(self):
        row = svg_facts(b'<svg xmlns="http://www.w3.org/2000/svg" width="2em" viewBox="0 0 24 24"><g><path d="M0 0"/><use href="https://invalid.example/x.svg#a"/></g><script>ignored()</script></svg>')
        self.assertEqual(row['root_attributes']['width'], '2em')
        self.assertEqual(row['element_counts'], {'svg': 1, 'g': 1, 'path': 1, 'use': 1, 'script': 1})
        self.assertEqual(row['attribute_references'][0]['value'], 'https://invalid.example/x.svg#a')
        self.assertEqual(row['active_content_markers'], ['script'])
        self.assertFalse(row['rendered'])
        self.assertFalse(row['references_fetched'])

    def test_utf16_entity_declarations_rejected(self):
        data = '<?xml version="1.0" encoding="utf-16"?><!DOCTYPE svg [<!ENTITY x "payload">]><svg>&x;</svg>'.encode('utf-16')
        with self.assertRaisesRegex(ValueError, 'DTD'):
            svg_facts(data)

    def test_source_byte_tampering_rejected(self):
        row, payloads = self.material_record('assets/A/SVG/ic_a_24_regular.svg', b'<svg/>')
        payloads[next(iter(payloads))] = b'<svg><path/></svg>'
        with self.assertRaisesRegex(ValueError, 'checksum'):
            prepare('fluent-icons', [row], payloads)

    def test_metadata_nulls_and_empty_fields_preserved(self):
        metadata = {'name': None, 'description': '', 'metaphor': [], 'size': [24, 20]}
        row, payloads = self.material_record('assets/A/metadata.json', json.dumps(metadata).encode(), 'annotation')
        result = prepare('fluent-icons', [row], payloads)
        self.assertEqual(result[1][0]['source_metadata'], metadata)
        self.assertIsNone(result[1][0]['human_preference_label'])

    def test_localized_directories_and_unpaired_metadata_stay_separate(self):
        def vector(directory, variant):
            p = f'assets/{directory}/SVG/ic_a_24_{variant}.svg'
            return {'source_path': p, 'reference_id': p, 'material': {'sha256': p}}
        vectors = [vector('A', 'regular'), vector('A', 'filled'), vector('A/ar', 'regular')]
        metadata = [{'source_path': 'assets/B/metadata.json', 'reference_id': 'B'}]
        rows = fluent_groups(vectors, metadata)
        self.assertEqual(len(rows), 3)
        by_path = {r['source_directory']: r for r in rows}
        self.assertTrue(by_path['assets/A']['regular_filled_pair_present'])
        self.assertFalse(by_path['assets/A/ar']['regular_filled_pair_present'])
        self.assertEqual(by_path['assets/B']['variants'], {})
        self.assertFalse(by_path['assets/A']['missing_upstream_files_inferred'])

    def test_ambiguous_variant_rejected(self):
        row = {'source_path': 'assets/A/SVG/ic_a_24_regular.svg', 'reference_id': 'a', 'material': {'sha256': 'a'}}
        with self.assertRaisesRegex(ValueError, 'Duplicate directory variant'):
            fluent_groups([row, copy.deepcopy(row)], [])

    def test_duplicate_source_record_rejected(self):
        row, payloads = self.material_record('assets/A/SVG/ic_a_24_regular.svg', b'<svg/>')
        with self.assertRaisesRegex(ValueError, 'Duplicate record'):
            prepare('fluent-icons', [row, copy.deepcopy(row)], payloads)

    def test_archive_tampering_rejected_before_parse(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'catalog/packages').mkdir(parents=True)
            data = b'<svg/>'
            row, _ = self.material_record('assets/A/SVG/ic_a_24_regular.svg', data)
            material = row['assets'][0]
            material.update({'archive': 'test.tar', 'member': 'files/a.svg'})
            archive = root / 'test.tar'
            with tarfile.open(archive, 'w:') as handle:
                info = tarfile.TarInfo('files/a.svg'); info.size = len(data)
                handle.addfile(info, io.BytesIO(data))
            payload = archive.read_bytes()
            package = {'archive': 'test.tar', 'storage': 'git_chunks', 'bytes': len(payload),
                       'sha256': hashlib.sha256(payload).hexdigest()}
            (root / 'catalog/packages/test.tar.json').write_text(json.dumps(package))
            recovered, receipts = read_payloads(root, [row], root)
            self.assertEqual(recovered[material['sha256']], data)
            self.assertEqual(receipts[0]['selected_unique_members_verified'], 1)
            archive.write_bytes(payload[:-1] + b'X')
            with self.assertRaisesRegex(ValueError, 'Archive checksum'):
                read_payloads(root, [row], root)
