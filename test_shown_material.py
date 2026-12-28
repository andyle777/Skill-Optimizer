#!/usr/bin/env python3
"""Tests for shown_material.explain_resolution (29 Dec 2026,
Google-150 programme B1): the sufficient-context feedback log
for the shared shown-material resolver. The load-bearing pin
is agreement — explain_resolution's winner must be exactly
resolve_shown_material's winner on every layout, so the
explanation can never describe a different resolution than
the one the scorer used. Also pins the board path: a filing
whose material is not locatable is listed not_verifiable
WITH its material_search log attached.

Run: python3 -m unittest test_shown_material
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "cert-board"))
import shown_material  # noqa: E402
import board_score  # noqa: E402


class TestExplainResolution(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.run = self.root / "run"
        (self.run / "prompts").mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def agree(self, task="t1", axis=None):
        text, path = shown_material.resolve_shown_material(
            self.run, task, axis)
        expl = shown_material.explain_resolution(self.run, task, axis)
        self.assertEqual(expl["winner"], path)
        return text, expl

    def test_winner_in_run_dir(self):
        (self.run / "prompts" / "t1.txt").write_text("material\n")
        text, expl = self.agree()
        self.assertEqual(text, "material\n")
        self.assertEqual(expl["candidates"][0]["status"], "winner")
        self.assertEqual(expl["candidates"][1]["status"], "shadowed")

    def test_axis_candidate_wins_first(self):
        (self.run / "prompts" / "t1.txt").write_text("plain\n")
        (self.run / "prompts" / "t1-spec.txt").write_text("axis\n")
        text, expl = self.agree(axis="spec")
        self.assertEqual(text, "axis\n")
        statuses = [c["status"] for c in expl["candidates"]]
        self.assertEqual(statuses[0], "winner")

    def test_empty_candidate_skipped_parent_wins(self):
        (self.run / "prompts" / "t1.txt").write_text("   \n")
        (self.root / "prompts").mkdir()
        (self.root / "prompts" / "t1.txt").write_text("parent\n")
        text, expl = self.agree()
        self.assertEqual(text, "parent\n")
        statuses = [c["status"] for c in expl["candidates"]]
        self.assertEqual(statuses, ["empty", "winner"])

    def test_nothing_locatable(self):
        text, expl = self.agree()
        self.assertIsNone(text)
        self.assertIsNone(expl["winner"])
        self.assertTrue(all(c["status"] == "not_regular"
                            for c in expl["candidates"]))

    def test_directory_candidate_is_not_regular(self):
        (self.run / "prompts" / "t1.txt").mkdir()
        text, expl = self.agree()
        self.assertIsNone(text)
        self.assertEqual(expl["candidates"][0]["status"],
                         "not_regular")

    def test_symlink_escape_is_named(self):
        outside = self.root / "outside.txt"
        outside.write_text("secret\n")
        (self.run / "prompts" / "t1.txt").symlink_to(outside)
        text, expl = self.agree()
        self.assertIsNone(text)
        self.assertEqual(expl["candidates"][0]["status"],
                         "escapes_prompts_dir")


class TestBoardNotVerifiableCarriesSearch(unittest.TestCase):
    def test_entry_carries_material_search(self):
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "run"
            (run / "raw").mkdir(parents=True)
            task = next(t for t in board_score.TASKS
                        if board_score.GT.get(t))
            gt = board_score.GT[task][0]
            filing = {"defect": gt["defect"], "class": gt["class"],
                      "file": gt["file"], "line": 1,
                      "evidence": gt["evidence_quote"],
                      "detail": gt["defect"]}
            (run / "raw" / f"{task}.txt").write_text(
                json.dumps([filing]))
            res = board_score.score_run(run, legacy=False)
            nv = [e for e in res["not_verifiable_filings_list"]
                  if e["task"] == task]
            self.assertEqual(len(nv), 1)
            search = nv[0]["material_search"]
            self.assertIsNone(search["winner"])
            self.assertTrue(search["candidates"])
            self.assertTrue(all(c["status"] == "not_regular"
                                for c in search["candidates"]))


if __name__ == "__main__":
    unittest.main()
