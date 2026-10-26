import copy
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_distillation import build_knowledge, build_taste, load_source, validate_preferences


class DistillationTests(unittest.TestCase):
    def fixture(self, second_evaluator=False):
        assets = [{"asset_id": i, "model": "model-" + str(i), "track": "aesthetics", "image_path": str(i) + ".png"} for i in range(1, 5)]
        images = {str(i) + ".png": {"sha256": hashlib.sha256(str(i).encode()).hexdigest(), "archive": "verified.tar", "member": str(i) + ".png", "role": "image"} for i in range(1, 5)}
        tables = {"assets": assets, "prompts": [{"prompt_id": 7, "prompt_id_src": 70, "track": "aesthetics", "dimension": "preference", "prompt_text": "A source design brief"}],
                  "evaluators": [{"evaluator_id": "expert-a", "tracks": ["aesthetics"]}], "rankings": [], "hallucinations": []}
        for i in range(1, 5):
            tables["rankings"].append({"eval_round_stage_id": 1, "dimension": "preference", "track": "aesthetics", "prompt_id": 7,
                                       "asset_id": i, "evaluator_id": "expert-a", "rank": i})
        if second_evaluator:
            tables["evaluators"].append({"evaluator_id": "expert-b", "tracks": ["aesthetics"]})
            tables["rankings"] += [{**r, "evaluator_id": "expert-b", "eval_round_stage_id": 2, "rank": 5-r["rank"]} for r in tables["rankings"][:4]]
        return tables, images

    def test_opposing_personal_preferences_are_preserved(self):
        tables, images = self.fixture(second_evaluator=True)
        result = build_taste(tables, images, "snapshot")
        self.assertEqual(len(result["preferences"]), 12)
        self.assertEqual(len(result["panels"]), 6)
        self.assertEqual(result["summary"]["panel_comparisons_with_opposing_preferences"], 6)
        for panel in result["panels"]:
            self.assertEqual((panel["votes_a"], panel["votes_b"], panel["distinct_evaluators"]), (1, 1, 2))
        self.assertEqual({p["evaluator_id"] for p in result["preferences"]}, {"expert-a", "expert-b"})
        self.assertTrue(all(p["suggested_split"] == "unassigned" for p in result["preferences"]))

    def test_ambiguous_eight_asset_panel_is_quarantined(self):
        tables, images = self.fixture()
        for row in tables["assets"][:]:
            aid = row["asset_id"] + 4
            tables["assets"].append({**row, "asset_id": aid, "image_path": str(aid) + ".png"})
            images[str(aid) + ".png"] = {**images[str(row["asset_id"]) + ".png"], "sha256": hashlib.sha256(str(aid).encode()).hexdigest()}
        tables["rankings"] += [{**r, "asset_id": r["asset_id"] + 4} for r in tables["rankings"][:4]]
        result = build_taste(tables, images, "snapshot")
        self.assertEqual(result["preferences"], [])
        self.assertEqual(result["ties"], [])
        self.assertEqual(result["summary"]["quarantined_rank_rows"], 8)
        self.assertIn("multiple_images_per_model_ambiguous_session", result["quarantine"][0]["reasons"])

    def test_real_tie_is_retained_without_manufactured_winner(self):
        tables, images = self.fixture()
        tables["rankings"][1]["rank"] = 1
        result = build_taste(tables, images, "snapshot")
        self.assertEqual(len(result["preferences"]), 5)
        self.assertEqual(len(result["ties"]), 1)
        self.assertEqual(result["ties"][0]["asset_ids"], [1, 2])
        self.assertEqual(result["quarantine"], [])

    def test_broken_foreign_key_does_not_produce_partial_training_panel(self):
        tables, images = self.fixture()
        tables["rankings"][0]["asset_id"] = 999
        result = build_taste(tables, images, "snapshot")
        self.assertEqual(result["preferences"], [])
        self.assertEqual(result["summary"]["quarantined_rank_rows"], 4)
        self.assertIn("unresolved_foreign_key", result["quarantine"][0]["reasons"])

    def test_source_provenance_detects_a_flipped_label(self):
        tables, images = self.fixture()
        result = build_taste(tables, images, "snapshot")
        bad = copy.deepcopy(result["preferences"])
        bad[0]["chosen_asset_id"], bad[0]["rejected_asset_id"] = bad[0]["rejected_asset_id"], bad[0]["chosen_asset_id"]
        with self.assertRaisesRegex(ValueError, "differs from the source ranking"):
            validate_preferences(bad, {p["prompt_id"]: p for p in tables["prompts"]}, {a["asset_id"]: a for a in tables["assets"]}, tables["rankings"], "snapshot")

    def test_hallucination_values_and_unresolved_duplicate_votes_are_preserved(self):
        tables, images = self.fixture()
        vote = {"asset_id": None, "hallucination_value": 2, "hallucination_flag": "Major"}
        tables["hallucinations"] = [vote.copy(), vote.copy()]
        result = build_taste(tables, images, "snapshot")
        self.assertEqual(result["hallucinations"], tables["hallucinations"])
        self.assertEqual(result["summary"]["hallucination_rows"], 2)
        self.assertEqual(result["summary"]["hallucination_null_asset_rows"], 2)
        self.assertEqual(result["summary"]["hallucination_value_counts"], {"2": 2})

    def test_offline_missing_cache_never_restores_raw_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            with mock.patch("link_crello.archive_reader") as restore:
                with self.assertRaisesRegex(FileNotFoundError, "cache is incomplete"):
                    load_source(Path(directory), allow_restore=False)
                restore.assert_not_called()

    def test_pattern_quotes_retain_exact_source_spans_without_general_laws(self):
        note = "Low contrast was intentional here. Typography differs between examples."
        locator = {"sha256": "a"*64, "archive": "source.tar", "member": "source.json", "role": "annotation"}
        designs = [{"design_id": "one", "aesthetic_notes": note, "description": "Source description", "design_intent": "Source intent", "features": {},
                    "assets": {"layout": locator, "annotation": locator, "render": {**locator, "role": "image"}},
                    "source_url": "https://example.com", "license": "CC-BY-4.0", "category": "Poster"}]
        cards, patterns = build_knowledge(designs)
        self.assertEqual(cards[0]["target"]["aesthetic_notes"], note)
        self.assertTrue(patterns)
        for pattern in patterns:
            self.assertFalse(pattern["universal_rule"])
            for evidence in pattern["examples"]:
                self.assertEqual(evidence["quote"], note[evidence["char_start"]:evidence["char_end"]])


if __name__ == "__main__":
    unittest.main()
