#!/usr/bin/env python3
"""Tests for heldout_gate.py (26 Dec 2026). Synthetic run dirs
over the real board fixtures (read-only); seals land in temp
manifest paths only. Run: python3 -m unittest test_heldout_gate
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import board_score  # noqa: E402
import heldout_gate  # noqa: E402

BOARD = Path(__file__).resolve().parent / "board"


def perfect_filings(task, material_lines):
    """Filings that match every planted finding of `task` and
    anchor in the given material (evidence quotes appended)."""
    filings = []
    for m in board_score.GT.get(task, []):
        material_lines.append(m["evidence_quote"])
        filings.append({
            "defect": m["defect"], "class": m["class"],
            "file": m["file"], "line": 1,
            "evidence": m["evidence_quote"],
            "detail": m["defect"]})
    return filings


def write_run(run_dir, tasks, degrade=()):
    run_dir = Path(run_dir)
    (run_dir / "raw").mkdir(parents=True)
    (run_dir / "prompts").mkdir(parents=True)
    for task in tasks:
        spec = BOARD / task / "spec.md"
        if not spec.is_file():
            spec = BOARD / task / "standards.md"
        material = [spec.read_text()] if spec.is_file() else []
        filings = perfect_filings(task, material)
        (run_dir / "prompts" / f"{task}.txt").write_text(
            "\n".join(material))
        if task in degrade:
            filings = []
        (run_dir / "raw" / f"{task}.txt").write_text(
            json.dumps(filings))
    return run_dir


class HeldoutGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.manifest = self.tmp / "heldout-manifest.json"
        self.body = heldout_gate.seal(manifest_path=self.manifest)
        self.heldout = sorted(self.body["tasks"])

    def test_selection_is_deterministic_and_stratified(self):
        again = heldout_gate.select_heldout()
        self.assertEqual(again, self.heldout)
        slices = {"-".join(t.split("-")[:2]) for t in self.heldout}
        all_slices = {"-".join(t.split("-")[:2])
                      for t in board_score.TASKS}
        self.assertEqual(slices, all_slices)
        self.assertGreaterEqual(len(self.heldout), 20)

    def test_seal_verify_roundtrip(self):
        ok, detail = heldout_gate.verify(self.manifest)
        self.assertTrue(ok, detail)
        self.assertEqual(detail["broken_tasks"], [])
        self.assertEqual(detail["heldout_tasks"],
                         len(self.heldout))

    def test_tampered_manifest_is_broken_and_gate_refuses(self):
        body = json.loads(self.manifest.read_text())
        victim = self.heldout[0]
        body["tasks"][victim] = "0" * 64
        # Re-seal the tampered body so ONLY the per-task
        # fingerprint is wrong (the seal field itself is kept
        # consistent) — the per-task check must still catch it.
        body["seal"] = heldout_gate._sha(
            heldout_gate._canonical(
                {k: v for k, v in body.items() if k != "seal"}))
        self.manifest.write_text(json.dumps(body, indent=2))
        ok, detail = heldout_gate.verify(self.manifest)
        self.assertFalse(ok)
        self.assertIn(victim, detail["broken_tasks"])
        result = heldout_gate.evaluate(self.tmp / "a", self.tmp / "b",
                                       self.manifest)
        self.assertEqual(result["verdict"], "REFUSED")

    def test_missing_seal_is_a_clean_refusal(self):
        result = heldout_gate.evaluate(
            self.tmp / "a", self.tmp / "b",
            self.tmp / "no-such-manifest.json")
        self.assertEqual(result["verdict"], "REFUSED")
        self.assertIn("no seal", result["reason"] +
                      json.dumps(result.get("verify", {})))

    def test_equal_runs_adopt_and_regressed_run_rejects(self):
        tasks = self.heldout[:8]
        baseline = write_run(self.tmp / "baseline", tasks)
        same = write_run(self.tmp / "same", tasks)
        result = heldout_gate.evaluate(baseline, same, self.manifest)
        self.assertEqual(result["verdict"], "ADOPT", result)
        self.assertEqual(result["mean_diff_gate"], 0.0)
        self.assertIn("N-limit", result["n_limit"])
        degraded_task = next(
            t for t in tasks if board_score.GT.get(t))
        worse = write_run(self.tmp / "worse", tasks,
                          degrade={degraded_task})
        result = heldout_gate.evaluate(baseline, worse, self.manifest)
        self.assertEqual(result["verdict"], "REJECT", result)
        self.assertTrue(any(degraded_task in r
                            for r in result["reasons"]), result)
        self.assertIn("buffer_entry", result)


if __name__ == "__main__":
    unittest.main()
