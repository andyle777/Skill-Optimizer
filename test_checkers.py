#!/usr/bin/env python3
"""Tests for check_leakage.py and check_usage.py (29 Dec 2026,
Google-150 supplement S159 — MLE-STAR's DATA LEAKAGE and DATA
USAGE checker agents, translated to this rig). Each checker is
pinned against a SEEDED fixture that commits its failure mode
and a CLEAN fixture that does not:

- leakage seeded: a candidate prompt carrying a line verbatim
  from cert-missing-05's expected.md — a task sealed held-out
  in cert-board/heldout-manifest.json, so the line is grader
  material the candidate must never see before scoring;
- leakage clean: the bundled example's own prompts, and a held-
  out task's own spec (material the reviewer is entitled to);
- usage seeded: a candidate for the bundled example task that
  carries only the diff, ignoring the spec.md and
  CODING_STANDARDS.md its TASK.md provides;
- usage clean: the bundled example's own prompts, which embed
  both provided sources under their section headers.

Run: python3 -m unittest test_checkers
"""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_leakage  # noqa: E402
import check_usage  # noqa: E402

EXAMPLE = HERE / "examples" / "task-1-builtin-dispatch"
EXAMPLE_PROMPTS = [EXAMPLE / "prompts" / "task-1-builtin-dispatch-spec.txt",
                   EXAMPLE / "prompts" / "task-1-builtin-dispatch-standards.txt"]
SEEDED_LEAK_LINE = ("- [missing] Missing required function "
                    "format_ticket0 (file: src/queue5.py)")


def board_items():
    return check_leakage.heldout_lines(
        check_leakage.board_heldout_sources())


class TestLeakageChecker(unittest.TestCase):
    def test_board_heldout_set_is_populated(self):
        items = board_items()
        self.assertGreater(len(items), 100)
        self.assertTrue(any("cert-missing-05" in it["source"]
                            for it in items))

    def test_seeded_leak_is_flagged(self):
        candidate = ("Review the diff provided.\n"
                     + SEEDED_LEAK_LINE + "\n")
        findings = check_leakage.leakage_findings(candidate,
                                                  board_items())
        self.assertEqual(len(findings), 1)
        self.assertIn("cert-missing-05", findings[0]["source"])

    def test_seeded_leak_fails_check(self):
        with tempfile.TemporaryDirectory() as td:
            cand = Path(td) / "cand.txt"
            cand.write_text("Review the diff.\n"
                            + SEEDED_LEAK_LINE + "\n")
            self.assertFalse(check_leakage.check([cand],
                                                 board_items()))

    def test_clean_example_prompts_pass(self):
        text = "\n".join(p.read_text() for p in EXAMPLE_PROMPTS)
        self.assertEqual(check_leakage.leakage_findings(
            text, board_items()), [])
        self.assertTrue(check_leakage.check(EXAMPLE_PROMPTS,
                                            board_items()))

    def test_heldout_tasks_own_spec_is_clean(self):
        # Material the reviewer is entitled to (a held-out
        # task's own spec) must not trip the checker.
        spec = (HERE / "cert-board" / "board" / "cert-missing-05"
                / "spec.md")
        self.assertEqual(check_leakage.leakage_findings(
            spec.read_text(), board_items()), [])

    def test_line_shared_with_legit_material_is_not_heldout(self):
        line = ("- [missing] Missing required function "
                "shared_name0 (file: src/x.py)")
        items = check_leakage.heldout_lines(
            [("t/expected.md", line + "\n")],
            exclude_texts=["The spec requires: " + line])
        self.assertEqual(items, [])

    def test_missing_candidate_file_fails_without_traceback(self):
        self.assertFalse(check_leakage.check(
            ["/nonexistent/candidate.txt"], board_items()))


class TestUsageChecker(unittest.TestCase):
    def test_example_task_declares_two_sources(self):
        sources = check_usage.provided_sources(EXAMPLE)
        self.assertEqual([s["name"] for s in sources],
                         ["spec.md", "CODING_STANDARDS.md"])

    def test_clean_example_prompts_use_every_source(self):
        text = "\n".join(p.read_text() for p in EXAMPLE_PROMPTS)
        sources = check_usage.provided_sources(EXAMPLE)
        self.assertEqual(check_usage.usage_problems(text, sources),
                         [])
        self.assertTrue(check_usage.check(EXAMPLE_PROMPTS, EXAMPLE))

    def test_seeded_ignore_is_flagged(self):
        with tempfile.TemporaryDirectory() as td:
            cand = Path(td) / "cand.txt"
            cand.write_text("Review only the diff provided.\n"
                            "--- diff ---\n(no sources embedded)\n")
            sources = check_usage.provided_sources(EXAMPLE)
            self.assertEqual(
                check_usage.usage_problems(cand.read_text(), sources),
                ["spec.md", "CODING_STANDARDS.md"])
            self.assertFalse(check_usage.check([cand], EXAMPLE))

    def test_source_used_by_full_text_without_header(self):
        with tempfile.TemporaryDirectory() as td:
            task = Path(td) / "task"
            (task / "base").mkdir(parents=True)
            (task / "TASK.md").write_text(
                "# t\n\nThe repo carries a spec (`spec.md`).\n")
            spec_text = "# Spec\n\nAdd a widget that frobs the gizmo.\n"
            (task / "base" / "spec.md").write_text(spec_text)
            cand = Path(td) / "cand.txt"
            cand.write_text("Brief.\n" + spec_text)
            sources = check_usage.provided_sources(task)
            self.assertEqual([s["name"] for s in sources], ["spec.md"])
            self.assertEqual(
                check_usage.usage_problems(cand.read_text(), sources),
                [])

    def test_task_with_no_sources_passes(self):
        with tempfile.TemporaryDirectory() as td:
            task = Path(td) / "task"
            task.mkdir()
            (task / "TASK.md").write_text("# t\n\nNothing provided.\n")
            cand = Path(td) / "cand.txt"
            cand.write_text("anything\n")
            self.assertEqual(check_usage.provided_sources(task), [])
            self.assertTrue(check_usage.check([cand], task))

    def test_missing_candidate_file_fails_without_traceback(self):
        self.assertFalse(check_usage.check(
            ["/nonexistent/candidate.txt"], EXAMPLE))


if __name__ == "__main__":
    unittest.main()
