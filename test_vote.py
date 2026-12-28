#!/usr/bin/env python3
"""Tests for vote.py's distribution reporting (29 Dec 2026,
Google-150 programme B1). The kept/abstain rule is unchanged;
what is pinned here is the new reporting: every entry carries
vote_share and contested, and contested names the items the
reps split on (presence or class) instead of letting the
majority verdict present a divided judgment as a single
truth (GOOGLE-BENCHMARK-RATERS-TRADEOFF-2026).

Run: python3 -m unittest test_vote
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vote  # noqa: E402


def filing(token, cls="bug"):
    # Defect/detail carry ONLY the identity token: free-identity
    # merging keys on shared identifier tokens and on defect+
    # detail token Jaccard >= 0.4, so any shared boilerplate
    # wording would glue distinct identities into one group.
    return {"defect": token, "class": cls,
            "file": "x.py", "line": 1, "evidence": "e",
            "detail": token}


class TestDistributionReporting(unittest.TestCase):
    def setUp(self):
        # Three reps over an unknown task (no GT identities —
        # free grouping by shared identifier token).
        self.reps = [
            [filing("alpha_path"), filing("beta_path"),
             filing("gamma_path"), filing("delta_path")],
            [filing("alpha_path"), filing("beta_path"),
             filing("delta_path")],
            [filing("alpha_path", cls="smell"),
             filing("delta_path")],
        ]
        self.kept, self.abstain = vote.aggregate(
            self.reps, "no-such-task", "spec")
        self.by_id = {e["identity"]: e
                      for e in self.kept + self.abstain}

    def test_unanimous_same_class_not_contested(self):
        e = self.by_id[[k for k in self.by_id
                        if "delta" in k][0]]
        self.assertEqual(e["votes"], 3)
        self.assertEqual(e["vote_share"], 1.0)
        self.assertFalse(e["contested"])

    def test_class_split_is_contested_even_when_unanimous(self):
        e = self.by_id[[k for k in self.by_id
                        if "alpha" in k][0]]
        self.assertEqual(e["votes"], 3)
        self.assertEqual(e["vote_share"], 1.0)
        self.assertTrue(e["contested"])
        self.assertEqual(e["class_votes"], {"bug": 2, "smell": 1})

    def test_majority_keep_reports_its_share(self):
        e = self.by_id[[k for k in self.by_id
                        if "beta" in k][0]]
        self.assertIn(e, self.kept)
        self.assertEqual(e["vote_share"], 0.667)
        self.assertTrue(e["contested"])

    def test_minority_abstain_reports_its_share(self):
        e = self.by_id[[k for k in self.by_id
                        if "gamma" in k][0]]
        self.assertIn(e, self.abstain)
        self.assertEqual(e["vote_share"], 0.333)
        self.assertTrue(e["contested"])

    def test_majority_rule_unchanged(self):
        # 2-of-3 and 3-of-3 keep; 1-of-3 abstains — the strict
        # majority rule the recorded gates pin.
        self.assertEqual(len(self.kept), 3)
        self.assertEqual(len(self.abstain), 1)


if __name__ == "__main__":
    unittest.main()
