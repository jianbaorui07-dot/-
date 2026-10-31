import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from collect_rico_train_metadata import bounded_response, checked, plans


class Response:
    status_code = 200
    def __init__(self, chunks, headers=None):
        self.chunks, self.headers = chunks, headers or {}
    def iter_content(self, size):
        return iter(self.chunks)


class RicoTrainIntakeTests(unittest.TestCase):
    def test_reviewed_plans_are_text_only_and_within_bounds(self):
        p = plans()
        self.assertEqual(sum(len(s['files']) for s in p.values()), 5)
        self.assertEqual(sum(size for s in p.values() for blob, size in s['files'].values()), 31152523)

    def test_actual_length_encoding_and_stream_overrun_are_checked(self):
        self.assertEqual(bounded_response(Response([b'ab', b'cd'], {'Content-Length': '4'}), 4), b'abcd')
        for response in [Response([b'ab']), Response([b'abcde']), Response([b'abcd'], {'Content-Length': '5'}), Response([b'abcd'], {'Content-Encoding': 'gzip'})]:
            with self.assertRaises(ValueError):
                bounded_response(response, 4)

    def test_fixed_git_blob_required_and_http_denial_is_not_retried(self):
        data = b'original source text\n'
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        checked(data, blob, len(data))
        with self.assertRaises(ValueError):
            checked(data[:-1] + b'X', blob, len(data))
        denied = Response([])
        denied.status_code = 403
        with self.assertRaises(RuntimeError):
            bounded_response(denied, 4)
