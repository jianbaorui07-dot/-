import copy
import hashlib
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from distill_pamela import build_ratings, normalize_image_path


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


class PamelaDistillationTests(unittest.TestCase):
    def fixture(self):
        images = {f"images/{i}.png": {"source_path": f"images/{i}.png", "sha256": digest(str(i)),
                  "archive": "verified.tar", "member": str(i), "role": "image"} for i in range(1, 4)}

        def row(iid, user, score):
            return {"image_path": f"./images/{iid}.png", "image_id": iid, "participant_id": user,
                    "image_metadata": {"prompt": f"Image {iid}", "style": None, "type": "Photorealism"},
                    "user_demographics": {"age": 30, "gender": "source-field", "nationality": "source-field"},
                    "original_score": score, "quality_label": None}

        tables = {"train": [row(1, "p_a", 1.0), row(1, "p_b", 5.0)],
                  "test_seen": [row(2, "p_a", 2.8129999999999997)],
                  "test_unseen": [row(2, "p_c", 3.497)]}
        return tables, images, {split: digest(split) for split in tables}

    def test_individual_disagreement_and_original_float_are_preserved(self):
        tables, images, hashes = self.fixture()
        original = copy.deepcopy(tables)
        families, summary = build_ratings(tables, images, hashes)
        self.assertEqual([r["original_score"] for r in families["ratings-train"]], [1.0, 5.0])
        self.assertEqual(families["ratings-test_seen"][0]["original_score"], 2.8129999999999997)
        self.assertEqual(summary["train_samples"], 2)
        self.assertEqual(summary["held_out_samples"], 2)
        self.assertEqual(summary["participants"], 3)
        self.assertEqual(tables, original)

    def test_null_styles_and_labels_survive_without_demographic_copies(self):
        tables, images, hashes = self.fixture()
        families, summary = build_ratings(tables, images, hashes)
        self.assertIsNone(families["ratings-train"][0]["quality_label"])
        self.assertTrue(all(r["metadata"]["style"] is None for r in families["images"]))
        self.assertEqual(summary["null_style_rating_rows"], 4)
        self.assertFalse(summary["demographics_exported"])
        for rows in families.values():
            for row in rows:
                self.assertNotIn("user_demographics", row)
                self.assertNotIn("age", row)

    def test_repeated_observations_are_not_silently_deduplicated(self):
        tables, images, hashes = self.fixture()
        tables["train"].append(copy.deepcopy(tables["train"][0]))
        families, summary = build_ratings(tables, images, hashes)
        self.assertEqual(len(families["ratings-train"]), 3)
        self.assertEqual(len({r["sample_id"] for r in families["ratings-train"]}), 3)
        self.assertEqual(summary["repeated_split_image_participant_observations_retained"], 1)

    def test_art_prompt_rights_boundary_preserves_reference_without_training_text(self):
        tables, images, hashes = self.fixture()
        for row in tables["train"]:
            row["image_metadata"]["type"] = "Art"
            row["image_metadata"]["prompt"] = "An upstream reference-only prompt"
        families, summary = build_ratings(tables, images, hashes)
        image = next(r for r in families["images"] if r["image_id"] == 1)
        self.assertNotIn("prompt", image["metadata"])
        self.assertIn("LAPIS", image["prompt_reference"]["publisher_declared_origin"])
        self.assertEqual(image["prompt_reference"]["source_field"], "/image_metadata/prompt")
        self.assertEqual(summary["art_prompts_retained_as_source_references"], 1)
        self.assertEqual(len(families["ratings-train"]), 2)
        self.assertEqual(tables["train"][0]["image_metadata"]["prompt"], "An upstream reference-only prompt")

    def test_training_seen_and_unseen_boundaries_fail_closed(self):
        tables, images, hashes = self.fixture()
        tables["test_unseen"][0]["participant_id"] = "p_a"
        with self.assertRaisesRegex(ValueError, "seen/unseen protocol"):
            build_ratings(tables, images, hashes)
        tables, images, hashes = self.fixture()
        tables["test_seen"][0]["image_id"] = 1
        tables["test_seen"][0]["image_path"] = "./images/1.png"
        tables["test_seen"][0]["image_metadata"] = tables["train"][0]["image_metadata"]
        with self.assertRaisesRegex(ValueError, "seen/unseen protocol"):
            build_ratings(tables, images, hashes)

    def test_invalid_continuous_scores_are_not_clipped_or_filled(self):
        for value in (None, True, math.nan, math.inf, 0.0, 5.01):
            with self.subTest(value=value):
                tables, images, hashes = self.fixture()
                tables["train"][0]["original_score"] = value
                with self.assertRaisesRegex(ValueError, "Invalid original continuous rating"):
                    build_ratings(tables, images, hashes)

    def test_missing_material_and_conflicting_image_identity_are_rejected(self):
        tables, images, hashes = self.fixture()
        del images["images/1.png"]
        with self.assertRaisesRegex(ValueError, "absent from the verified corpus"):
            build_ratings(tables, images, hashes)
        tables, images, hashes = self.fixture()
        tables["train"][1]["image_metadata"]["style"] = "different"
        with self.assertRaisesRegex(ValueError, "Conflicting source image"):
            build_ratings(tables, images, hashes)

    def test_only_the_documented_relative_image_paths_are_accepted(self):
        self.assertEqual(normalize_image_path("./images/one.png"), "images/one.png")
        for path in ("../images/one.png", "/images/one.png", "images/subdir/one.png", None):
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    normalize_image_path(path)


if __name__ == "__main__":
    unittest.main()
