"""Synthetic manifest intake checks; no real board or model calls."""
import importlib.util
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SOURCE = Path(__file__).resolve().parent / "heldout_gate.py"


class ManifestIntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.board = self.root / "board"
        self.board.mkdir()
        (self.board / "manifest.json").write_text("[]", encoding="utf-8")
        self.scorer = types.ModuleType("board_score")
        self.scorer.TASKS = [f"cert-clean-{i:02}" for i in range(1, 5)]
        self.scorer.MANIFEST = []
        for task in self.scorer.TASKS:
            (self.board / task).mkdir()
        tasks = {task: {"score": 1.0, "status": "ok"}
                 for task in self.scorer.TASKS}
        self.scorer.score_run = Mock(return_value={"tasks": tasks})
        spec = importlib.util.spec_from_file_location("gate_under_test", SOURCE)
        self.gate = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"board_score": self.scorer}):
            spec.loader.exec_module(self.gate)
        self.gate.BOARD = self.board
        self.manifest = self.root / "seal.json"
        self.body = self.gate.seal(fraction=1, manifest_path=self.manifest)

    def write(self, body):
        body = dict(body)
        body.pop("seal", None)
        body["seal"] = self.gate._sha(self.gate._canonical(body))
        self.manifest.write_text(json.dumps(body), encoding="utf-8")

    def assert_refused(self):
        ok, _ = self.gate.verify(self.manifest)
        self.assertFalse(ok)
        result = self.gate.evaluate(self.root, self.root, self.manifest)
        self.assertEqual(result["verdict"], "REFUSED")
        self.scorer.score_run.assert_not_called()

    def test_malformed_tasks_and_missing_digest_refuse(self):
        for changed in ({"tasks": []}, {"tasks": {}},
                        {"tasks": {"../outside": "0" * 64}},
                        {"board_manifest_sha256": None}):
            with self.subTest(changed=changed):
                body = {**self.body, **changed}
                self.write(body)
                self.assert_refused()

    def test_invalid_margins_refuse_even_with_matching_seal(self):
        for name, value in (("mean_margin", float("nan")),
                            ("mean_margin", float("inf")),
                            ("task_floor", -1), ("task_floor", "0.5"),
                            ("min_paired", 0), ("min_paired", True)):
            with self.subTest(name=name, value=value):
                self.write({**self.body, "margins":
                            {**self.body["margins"], name: value}})
                self.assert_refused()

    def test_missing_margins_refuse(self):
        body = dict(self.body)
        del body["margins"]
        self.write(body)
        self.assert_refused()

    def test_valid_seal_adopts_and_scores(self):
        self.assertTrue(self.gate.verify(self.manifest)[0])
        self.assertEqual(self.gate.evaluate(self.root, self.root, self.manifest)
                         ["verdict"], "ADOPT")
        self.assertEqual(self.scorer.score_run.call_count, 4)

    def test_evaluation_reads_one_verified_snapshot(self):
        with patch.object(self.gate, "load_manifest",
                          wraps=self.gate.load_manifest) as load:
            self.assertEqual(self.gate.evaluate(self.root, self.root, self.manifest)
                             ["verdict"], "ADOPT")
            self.assertEqual(load.call_count, 1)


if __name__ == "__main__":
    unittest.main()
