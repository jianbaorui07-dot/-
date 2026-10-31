import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from publish_reviewed_metadata_commit import main


class MetadataPublicationGuards(unittest.TestCase):
    commit = 'c' * 40
    base = 'a' * 40
    raw = ('tree ' + 'b' * 40 + '\nparent ' + base +
           '\nauthor Worker <worker@example.invalid> 1000000000 +0000\n' +
           'committer Worker <worker@example.invalid> 1000000000 +0000\n\nReviewed metadata\n').encode()

    def git(self, *args):
        if args[0] == 'status': return b''
        if args == ('rev-parse', 'HEAD'): return self.commit.encode() + b'\n'
        if args[0] == 'cat-file': return self.raw
        if args[0] == 'diff': return b'.env\0'
        raise AssertionError('Unexpected local read')

    def test_uncommitted_changes_stop_before_any_network_operation(self):
        with patch('publish_reviewed_metadata_commit.git', return_value=b' M existing.txt\n'), patch('publish_reviewed_metadata_commit.api') as api:
            with self.assertRaises(ValueError): main(self.commit, Path('not-created.json'))
            api.assert_not_called()

    def test_changed_remote_main_stops_before_mutation(self):
        with patch('publish_reviewed_metadata_commit.git', side_effect=self.git), patch('publish_reviewed_metadata_commit.api', return_value={'commit': {'sha': 'd' * 40}}) as api:
            with self.assertRaises(ValueError): main(self.commit, Path('not-created.json'))
            self.assertEqual(api.call_args_list[0].args, ('GET', 'branches/main'))
            self.assertEqual(api.call_count, 1)

    def test_non_metadata_path_cannot_be_uploaded(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch('publish_reviewed_metadata_commit.git', side_effect=self.git), patch('publish_reviewed_metadata_commit.api', side_effect=[{'commit': {'sha': self.base}}, {'tree': {'sha': 'e' * 40}}]) as api:
                with self.assertRaises(ValueError): main(self.commit, Path(directory) / 'receipt.json')
                self.assertTrue(all(call.args[0] == 'GET' for call in api.call_args_list))
