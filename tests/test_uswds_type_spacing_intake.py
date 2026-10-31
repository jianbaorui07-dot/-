import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import collect_uswds_type_spacing as intake


class UswdsTypeSpacingIntakeTests(unittest.TestCase):
    def test_changed_native_asset_path_is_rejected_before_network(self):
        plan=json.loads(intake.PLAN.read_text());plan['files']['font.woff2']={'git_blob_sha':'0'*40,'bytes':42}
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'plan.json';path.write_text(json.dumps(plan))
            with patch.object(intake,'PLAN',path),patch.object(intake.requests,'get',side_effect=AssertionError('Network forbidden')) as get:
                with self.assertRaises(ValueError):intake.collect()
                get.assert_not_called()

    def test_missing_offline_or_corrupt_cached_text_is_not_downloaded_or_overwritten(self):
        plan=json.loads(intake.PLAN.read_text());original_root=intake.ROOT
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'plan.json';path.write_text(json.dumps(plan));cache=root/plan['cache'];cache.mkdir(parents=True)
            blob=intake.FILES['LICENSE.md'][0];raw=(original_root/plan['cache']/blob).read_bytes();(cache/blob).write_bytes(raw)
            with patch.object(intake,'ROOT',root),patch.object(intake,'PLAN',path),patch.object(intake.requests,'get',side_effect=AssertionError('Network forbidden')) as get:
                with self.assertRaises(FileNotFoundError):intake.collect(offline=True)
                bad=cache/intake.FILES['_data/tokens/spacing.yml'][0];bad.write_bytes(b'corrupt')
                with self.assertRaises(ValueError):intake.collect(offline=False)
                self.assertEqual(bad.read_bytes(),b'corrupt');self.assertEqual((cache/blob).read_bytes(),raw);get.assert_not_called()
