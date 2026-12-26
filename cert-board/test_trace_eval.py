#!/usr/bin/env python3
"""Tests for trace_eval.py (26 Dec 2026). Fabricated run dirs
over real board fixtures (read-only): two traces sharing the
same four failure shapes must author one candidate per shape at
the recurrence bar of 2, and none at a bar of 3. Also pins the
P-20/P-23 intake discipline on the trace path: a directory at a
raw path is a clean not_run, never a traceback or a hang.
Run: python3 -m unittest test_trace_eval
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402
import trace_eval  # noqa: E402

BOARD = Path(__file__).resolve().parent / "board"
# A defects task with >= 3 findings and a clean task, chosen
# from the live board at import time (no hard-coded ids beyond
# the slice shapes).
DEFECT_TASK = next(
    t for t in board_score.TASKS
    if len(board_score.GT.get(t, [])) >= 3
    and not t.startswith("cert-clean"))
CLEAN_TASK = next(t for t in board_score.TASKS
                  if t.startswith("cert-clean"))


def build_trace(run_dir):
    run_dir = Path(run_dir)
    (run_dir / "raw").mkdir(parents=True)
    (run_dir / "prompts").mkdir(parents=True)
    gt = board_score.GT[DEFECT_TASK]
    spec = BOARD / DEFECT_TASK / "spec.md"
    if not spec.is_file():
        spec = BOARD / DEFECT_TASK / "standards.md"
    material = spec.read_text() if spec.is_file() else ""
    f_wrong_class, f_anchored, f_phantom = gt[0], gt[1], gt[2]
    material += "\n" + f_wrong_class["evidence_quote"] \
        + "\n" + f_anchored["evidence_quote"]
    filings = [
        # wrong class for finding 0 (identity matches, class not)
        {"defect": f_wrong_class["defect"], "class": "style",
         "file": f_wrong_class["file"], "line": 1,
         "evidence": f_wrong_class["evidence_quote"],
         "detail": f_wrong_class["defect"]},
        # correct, anchored filing for finding 1
        {"defect": f_anchored["defect"], "class": f_anchored["class"],
         "file": f_anchored["file"], "line": 1,
         "evidence": f_anchored["evidence_quote"],
         "detail": f_anchored["defect"]},
        # correct identity for finding 2, evidence NOT in the
        # material -> gate-mode phantom exclusion
        {"defect": f_phantom["defect"], "class": f_phantom["class"],
         "file": f_phantom["file"], "line": 1,
         "evidence": "evidence text that appears nowhere",
         "detail": f_phantom["defect"]},
        # a pure invention -> false positive in both modes' terms
        {"defect": "invented frobnicate widget defect xyzzy",
         "class": "correctness", "file": "nope.py", "line": 1,
         "evidence": f_anchored["evidence_quote"],
         "detail": "invented frobnicate widget defect xyzzy"},
    ]
    # findings 3+ are simply never filed -> missed
    (run_dir / "prompts" / f"{DEFECT_TASK}.txt").write_text(material)
    (run_dir / "raw" / f"{DEFECT_TASK}.txt").write_text(
        json.dumps(filings))
    # clean task: correctly empty filings
    (run_dir / "prompts" / f"{CLEAN_TASK}.txt").write_text("")
    (run_dir / "raw" / f"{CLEAN_TASK}.txt").write_text("[]")
    return {"wrong_class": f_wrong_class, "phantom": f_phantom,
            "missed_ids": [m["id"] for m in gt[3:]]}


class TraceEvalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.expect = build_trace(self.tmp / "trace1")
        build_trace(self.tmp / "trace2")

    def test_recurring_failures_author_candidates(self):
        out = self.tmp / "candidates"
        summary = trace_eval.author(
            [self.tmp / "trace1", self.tmp / "trace2"], out,
            min_traces=2)
        modes = {}
        for c in summary["candidates"]:
            modes.setdefault(c["mode"], []).append(c)
        self.assertIn("wrong-class", modes)
        self.assertTrue(any(
            c["source_finding"] == self.expect["wrong_class"]["id"]
            for c in modes["wrong-class"]))
        self.assertIn("false-positive", modes)
        self.assertIn("evidence-excluded", modes)
        self.assertTrue(any(
            c.get("source_finding") == self.expect["phantom"]["id"]
            for c in modes["evidence-excluded"]))
        if self.expect["missed_ids"]:
            self.assertIn("missed", modes)
        # candidate layout: board shape + provenance, narrowed
        # expected for the wrong-class candidate
        wc = modes["wrong-class"][0]
        cdir = out / wc["candidate"]
        for name in ("TASK.md", "expected.md", "provenance.json"):
            self.assertTrue((cdir / name).is_file(), name)
        self.assertTrue((cdir / "base").is_dir())
        prov = json.loads((cdir / "provenance.json").read_text())
        self.assertEqual(prov["trace_count"], 2)
        self.assertEqual(prov["source_task"], DEFECT_TASK)
        self.assertIn(self.expect["wrong_class"]["defect"],
                      (cdir / "expected.md").read_text())
        self.assertTrue((out / "candidates.json").is_file())
        self.assertTrue((out / "CANDIDATES.md").is_file())

    def test_below_recurrence_bar_authors_nothing(self):
        out = self.tmp / "candidates3"
        summary = trace_eval.author(
            [self.tmp / "trace1", self.tmp / "trace2"], out,
            min_traces=3)
        self.assertEqual(summary["candidates_authored"], 0)
        self.assertGreater(summary["census_instances"]["missed"], 0)

    def test_directory_raw_is_clean_not_run(self):
        # P-20 discipline on the scoring path, P-23 shape on the
        # authorship path: neither may raise.
        weird = self.tmp / "weird"
        (weird / "raw" / f"{DEFECT_TASK}.txt").mkdir(parents=True)
        (weird / "prompts").mkdir()
        result = board_score.score_run(weird, legacy=True)
        self.assertEqual(
            result["tasks"][DEFECT_TASK]["status"], "not_run")
        status, filings = trace_eval.load_filings(
            weird / "raw" / f"{DEFECT_TASK}.txt")
        self.assertEqual(status, "not_run")
        self.assertEqual(filings, [])


if __name__ == "__main__":
    unittest.main()
