import copy
import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from distill_imagereward import build_relations, image_key, require_formal_package


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class ImageRewardDistillationTests(unittest.TestCase):
    def test_pending_package_cannot_be_promoted_by_catalog_location_alone(self):
        asset = {"archive": "one.tar"}
        require_formal_package(asset, {"archive":"one.tar", "storage":"git_chunks"})
        for package in ({"archive":"one.tar", "storage":"cloud_staging"},
                        {"archive":"one.tar", "storage":"github_release", "uploaded":False},
                        {"archive":"other.tar", "storage":"git_chunks"}):
            with self.subTest(package=package):
                with self.assertRaisesRegex(ValueError, "not a formally archived"):
                    require_formal_package(asset, package)

    def fixture(self):
        rows = [{"image_path": f"images/test/test_1/{i}.webp", "prompt_id": "one", "prompt": "A source prompt",
                 "classification": "Arts", "image_amount_in_total": 4, "rank": rank, "overall_rating": None,
                 "image_text_alignment_rating": 4, "fidelity_rating": 5} for i, rank in enumerate((1, 2, 2, 4), 1)]
        images = {f"test_1/{i}.webp": {"sha256": sha(str(i)), "archive": "formal.tar", "member": str(i)} for i in (1, 2, 3)}
        return {"test": rows}, images, {"test": sha("table")}

    def test_partial_panels_keep_ties_nulls_and_held_out_usage(self):
        tables, images, hashes = self.fixture()
        original = copy.deepcopy(tables)
        families, summary = build_relations(tables, images, hashes)
        self.assertEqual((summary["strict_preference_relations"], summary["tied_relations"]), (2, 1))
        self.assertEqual(summary["training_preference_relations"], 0)
        self.assertFalse(families["contexts"][0]["panel_complete"])
        self.assertEqual(families["contexts"][0]["published_panel_images"], 4)
        self.assertTrue(all(r["usage"] == "held_out_evaluation" for r in families["preferences"]))
        self.assertTrue(all(r["annotation"]["overall_rating"] is None for r in families["images"]))
        self.assertEqual(tables, original)

    def test_exact_or_pixel_equivalent_inputs_are_excluded_without_deleting_references(self):
        for field in ("sha256", "pixel_sha"):
            with self.subTest(field=field):
                tables, images, hashes = self.fixture()
                images["test_1/1.webp"][field] = sha("same")
                images["test_1/2.webp"][field] = sha("same")
                families, summary = build_relations(tables, images, hashes)
                self.assertEqual(summary["excluded_self_comparisons"], 1)
                self.assertEqual(summary["strict_preference_relations"], 1)
                self.assertEqual(summary["tied_relations"], 1)
                self.assertEqual(len(families["images"]), 3)

    def test_unarchived_source_images_never_enter_sample_pool(self):
        tables, images, hashes = self.fixture()
        del images["test_1/3.webp"]
        families, summary = build_relations(tables, images, hashes)
        self.assertEqual(summary["archived_image_references"], 2)
        self.assertEqual(summary["pending_image_references_promoted"], 0)
        self.assertEqual({r["image_id"] for r in families["images"]}, set(images))

    def test_same_prompt_in_distinct_source_splits_is_never_combined(self):
        tables, images, hashes = self.fixture()
        tables["test"] = tables["test"][:2]
        for row in tables["test"]:row["image_amount_in_total"] = 2
        tables["train"] = [{**r, "image_path": r["image_path"].replace("test", "train")} for r in tables["test"]]
        images = {k:v for k,v in images.items() if not k.endswith('3.webp')}
        images.update({k.replace('test','train'):dict(v) for k,v in list(images.items())})
        hashes["train"] = sha("other-table")
        families, summary = build_relations(tables, images, hashes)
        self.assertEqual(summary["training_preference_relations"], 1)
        self.assertEqual(summary["held_out_preference_relations"], 1)
        self.assertEqual(len({r["context_id"] for r in families["contexts"]}), 2)

    def test_inconsistent_panel_and_unknown_image_fail_closed(self):
        tables, images, hashes = self.fixture()
        tables["test"][0]["image_amount_in_total"] = 5
        with self.assertRaisesRegex(ValueError, "Inconsistent full source"):
            build_relations(tables, images, hashes)
        tables, images, hashes = self.fixture()
        images["test_1/unknown.webp"] = {"sha256":sha("unknown")}
        with self.assertRaisesRegex(ValueError, "lacks a source annotation"):
            build_relations(tables, images, hashes)

    def test_wrong_split_and_invalid_rank_are_not_repaired(self):
        with self.assertRaisesRegex(ValueError, "official split"):
            image_key("images/train/train_1/a.webp", "test")
        tables, images, hashes = self.fixture()
        tables["test"][0]["rank"] = 0
        with self.assertRaisesRegex(ValueError, "Invalid source ordinal"):
            build_relations(tables, images, hashes)

    def test_nonconsecutive_source_ranks_are_preserved_without_panel_size_cap(self):
        tables, images, hashes = self.fixture()
        tables["test"][2]["rank"] = 5
        families, summary = build_relations(tables, images, hashes)
        self.assertEqual(summary["panels_with_source_ranks_above_image_count"], 1)
        self.assertIn(5, families["contexts"][0]["source_rank_values"])
        self.assertTrue(any(r["rejected_rank"] == 5 for r in families["preferences"]))


if __name__ == "__main__":
    unittest.main()
