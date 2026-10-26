import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from group_training_splits import build_groups, verified_child


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


class SplitGroupingTests(unittest.TestCase):
    def fixture(self):
        contexts = [{"context_id": "one", "prompt_id": 1, "prompt_id_src": 10, "track": "aesthetics"},
                    {"context_id": "two", "prompt_id": 2, "prompt_id_src": 20, "track": "aesthetics"},
                    {"context_id": "three", "prompt_id": 3, "prompt_id_src": 30, "track": "aesthetics"}]
        assets = [{"asset_id": i, "material": {"sha256": sha(str(i))}} for i in range(1, 5)]
        preferences = [{"context_id": "one", "chosen_asset_id": 1, "rejected_asset_id": 2},
                       {"context_id": "two", "chosen_asset_id": 2, "rejected_asset_id": 3}]
        return [contexts, assets, preferences, [], [], [], [], {}]

    def test_shared_comparison_media_connects_all_evaluators_and_contexts(self):
        args = self.fixture()
        original = copy.deepcopy(args)
        result, summary = build_groups(*args)
        by_context = {r["context_id"]: r["split_group_id"] for r in result["taste-contexts"]}
        by_asset = {r["asset_id"]: r["split_group_id"] for r in result["taste-assets"]}
        self.assertEqual(by_context["one"], by_context["two"])
        self.assertEqual({by_asset[i] for i in (1, 2, 3)}, {by_context["one"]})
        self.assertNotEqual(by_context["one"], by_context["three"])
        self.assertNotEqual(by_asset[1], by_asset[4])
        self.assertEqual(summary["preference_relations_checked"], 2)
        self.assertFalse(summary["split_assigned"])
        self.assertEqual(args, original)

    def test_tied_and_quarantined_members_constrain_grouping_without_labels(self):
        args = self.fixture()
        args[3] = [{"context_id": "three", "asset_ids": [3, 4]}]
        args[4] = [{"original_rows": [{"prompt_id": 3, "asset_id": 1}]}]
        result, summary = build_groups(*args)
        self.assertEqual(len({r["split_group_id"] for r in result["taste-contexts"]}), 1)
        self.assertEqual(summary["preference_relations_checked"], 2)
        self.assertEqual(summary["tied_relations_checked"], 1)
        self.assertEqual(summary["quarantined_rank_rows_grouped"], 1)
        self.assertFalse(summary["quarantined_labels_promoted"])

    def test_missing_source_prompts_and_pixel_hashes_do_not_join_unknowns(self):
        args = self.fixture()
        args[0][0]["prompt_id_src"] = None
        args[0][1]["prompt_id_src"] = None
        args[2] = []
        result, _ = build_groups(*args)
        self.assertEqual(len({r["split_group_id"] for r in result["taste-contexts"]}), 3)
        self.assertEqual(len({r["split_group_id"] for r in result["taste-assets"]}), 4)

    def test_corrupted_or_external_manifest_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            path = base / "output.jsonl"
            path.write_bytes(b"changed\n")
            with self.assertRaisesRegex(ValueError, "checksum mismatch"):
                verified_child(base, {"path": path.name, "bytes": 8, "sha256": sha("original\n")})
            with self.assertRaisesRegex(ValueError, "Invalid manifest path"):
                verified_child(base, {"path": "../external.jsonl", "bytes": 0, "sha256": sha("")})

    def test_pixel_equivalence_crosses_sources_and_template_edges_are_transitive(self):
        args = self.fixture()
        args[1][0]["material"]["pixel_sha"] = sha("pixels")
        media = [{"source_path": f"design-{i}.png", "sha256": sha(f"different-file-{i}")} for i in (1, 2)]
        args[5] = [{"design_id": str(i), "sample_id": f"sample-{i}", "inputs": {"media": m}}
                   for i, m in enumerate(media, 1)]
        args[6] = [{"design_id": str(i), "template_id": "same-template", "assets": {"render": m}}
                   for i, m in enumerate(media, 1)]
        args[7] = {m["source_path"]: dict(m) for m in media}
        args[7][media[0]["source_path"]]["pixel_sha"] = sha("pixels")
        result, summary = build_groups(*args)
        target = next(r["split_group_id"] for r in result["taste-assets"] if r["asset_id"] == 1)
        self.assertEqual({r["split_group_id"] for r in result["lica-designs"]}, {target})
        self.assertEqual(summary["cross_source_groups"], 1)

    def test_source_prompt_collision_is_conservatively_grouped(self):
        args = self.fixture()
        args[0][1]["prompt_id_src"] = args[0][0]["prompt_id_src"]
        args[2] = []
        result, summary = build_groups(*args)
        ctx = {r["context_id"]: r["split_group_id"] for r in result["taste-contexts"]}
        self.assertEqual(ctx["one"], ctx["two"])
        self.assertEqual(summary["preference_relations_checked"], 0)

    def test_unresolved_comparison_and_changed_media_fail_closed(self):
        args = self.fixture()
        args[2][0]["chosen_asset_id"] = 99
        with self.assertRaisesRegex(ValueError, "split safety"):
            build_groups(*args)
        args = self.fixture()
        media = {"source_path": "one.png", "sha256": sha("expected")}
        args[5] = [{"design_id": "one", "sample_id": "sample-one", "inputs": {"media": media}}]
        args[6] = [{"design_id": "one", "template_id": "template", "assets": {"render": media}}]
        args[7] = {"one.png": {"sha256": sha("changed")}}
        with self.assertRaisesRegex(ValueError, "canonical-media pointer"):
            build_groups(*args)

    def test_reordering_inputs_does_not_change_group_identifiers(self):
        args = self.fixture()
        first, _ = build_groups(*args)
        for rows in args[:7]:
            rows.reverse()
        second, _ = build_groups(*args)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
