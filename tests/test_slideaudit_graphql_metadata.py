import copy
import hashlib
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_slideaudit_graphql_metadata import decode_nodes


class PinnedGraphQLTextTests(unittest.TestCase):
    def fixture(self):
        data = '{"text":"原文"}\n'.encode()
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        path = 'data/descriptions/slide_0145.json'
        plan = {'files': {path: [blob, len(data)]}}
        body = {'data': {'repository': {'blob0': {'oid': blob, 'byteSize': len(data), 'isBinary': False, 'text': data.decode()}}}}
        return path, plan, body, data

    def test_exact_unicode_and_final_newline_are_required(self):
        path, plan, body, data = self.fixture()
        self.assertEqual(decode_nodes([path], plan, body)[path], data)
        body['data']['repository']['blob0']['text'] = data.decode().rstrip('\n')
        with self.assertRaises(ValueError):
            decode_nodes([path], plan, body)

    def test_missing_binary_or_wrong_pinned_node_is_not_promoted(self):
        for change in [{'isBinary': True}, {'oid': '0' * 40}, {'text': None}]:
            path, plan, body, _ = self.fixture()
            body['data']['repository']['blob0'].update(change)
            with self.assertRaises(ValueError):
                decode_nodes([path], plan, body)
        path, plan, body, _ = self.fixture()
        with self.assertRaises(ValueError):
            decode_nodes([path], plan, {'errors': [{'message': 'Denied'}], 'data': None})
        with self.assertRaises(ValueError):
            decode_nodes([path], plan, {'data': None})
