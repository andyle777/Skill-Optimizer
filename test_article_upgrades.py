#!/usr/bin/env python3
"""Tests for the estate-article-upgrade B1 extension modules
(29 Dec 2026): one seeded fixture per matrix cell — the new
behaviour fails before / passes after, pinned per note.

- check_dp_claims (DP Synthetic Training Data): a DP claim
  stating epsilon and delta passes; the same claim omitting
  either fails.
- check_comparison (Few-Shot Tool Use): a report with an
  emulated-tool baseline and token costs passes; one lacking
  either is rejected.
- best_of_pool (Iterative BC-Max): per-item winners, worst
  item beside the mean, round cap 10 enforced.
- check_benchmark_fitness (Med-Gemini): seeded unfit items
  (missing information, multiple defensible answers) are
  flagged and counted in the unfit percentage.
- check_probabilistic (Probabilistic Reasoning): exact ground
  truth per task type, tail reported separately from bulk,
  a constant sample fails the sampling task.
- boundary_review (Active Learning, ADAPT): only disagreement
  / near-threshold candidates are routed; reviewer Kappa is
  the rubric ceiling.
- elo_anchor (AI Co-Scientist, ADAPT): a tournament ranking
  concordant with the benchmark anchors; a reversed one does
  not, and never promotes.
- acceptance_log (AI SWE at Google, ADAPT): acceptance rate
  per checker; a routinely overridden checker is flagged.
- aggregation_audit (Strategyproof Tournaments, ADAPT): the
  relaxed property is stated and the manipulation-gain bound
  is k/n, with flippable identities named.

Run: python3 -m unittest test_article_upgrades
"""
import random
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import acceptance_log  # noqa: E402
import aggregation_audit  # noqa: E402
import best_of_pool  # noqa: E402
import boundary_review  # noqa: E402
import check_benchmark_fitness  # noqa: E402
import check_comparison  # noqa: E402
import check_dp_claims  # noqa: E402
import check_probabilistic  # noqa: E402
import elo_anchor  # noqa: E402


class TestDpClaims(unittest.TestCase):
    def test_claim_with_both_parameters_passes(self):
        text = ("We release differentially private synthetic "
                "data with epsilon = 1.0 and delta = 1e-5.")
        self.assertEqual(check_dp_claims.dp_problems(text), [])

    def test_claim_without_parameters_fails_both(self):
        text = ("Our differential privacy guarantee protects "
                "the synthetic training data.")
        self.assertEqual(check_dp_claims.dp_problems(text),
                         ["epsilon", "delta"])

    def test_claim_with_epsilon_only_fails_delta(self):
        text = "Trained with differential privacy, epsilon: 0.5."
        self.assertEqual(check_dp_claims.dp_problems(text), ["delta"])

    def test_no_claim_no_problem(self):
        self.assertEqual(check_dp_claims.dp_problems(
            "Plain synthetic data, no privacy claim."), [])


class TestComparison(unittest.TestCase):
    def test_admissible_report(self):
        report = {"strategies": [
            {"name": "few-shot-tool", "kind": "tool",
             "score": 0.8, "token_cost": 9000},
            {"name": "emulated", "kind": "emulated_tool",
             "score": 0.82, "token_cost": 900}]}
        self.assertEqual(check_comparison.report_problems(report), [])

    def test_missing_emulated_baseline_rejected(self):
        report = {"strategies": [
            {"name": "few-shot-tool", "kind": "tool",
             "score": 0.8, "token_cost": 9000}]}
        problems = check_comparison.report_problems(report)
        self.assertTrue(any("emulated" in p for p in problems))

    def test_missing_token_cost_rejected(self):
        report = {"strategies": [
            {"name": "emulated", "kind": "emulated_tool",
             "score": 0.82}]}
        problems = check_comparison.report_problems(report)
        self.assertTrue(any("token cost" in p for p in problems))


class TestBestOfPool(unittest.TestCase):
    SCORES = {"item-a": {"s1": 0.9, "s2": 0.4},
              "item-b": {"s1": 0.3, "s2": 0.6}}

    def test_winners_worst_and_mean(self):
        r = best_of_pool.best_of_pool(self.SCORES, rounds_used=7)
        self.assertEqual(r["per_item_winner"],
                         {"item-a": "s1", "item-b": "s2"})
        self.assertEqual(r["worst_item"], "item-b")
        self.assertEqual(r["worst_item_best"], 0.6)
        self.assertAlmostEqual(r["mean_best"], 0.75)

    def test_round_cap_enforced(self):
        with self.assertRaises(ValueError):
            best_of_pool.best_of_pool(self.SCORES, rounds_used=11)
        # Exactly at the cap is admissible.
        best_of_pool.best_of_pool(self.SCORES, rounds_used=10)


class TestBenchmarkFitness(unittest.TestCase):
    ITEMS = [
        {"id": "ok-1", "prompt": "What is 2+2?", "expected": "4"},
        {"id": "missing-1", "prompt": "", "expected": "4"},
        {"id": "missing-2", "prompt": "What is 3+3?"},
        {"id": "multi-1", "prompt": "Best colour?",
         "expected": "blue",
         "defensible_answers": ["blue", "green"]},
    ]

    def test_seeded_unfit_flagged_and_counted(self):
        r = check_benchmark_fitness.audit(self.ITEMS)
        self.assertEqual(r["items_audited"], 4)
        self.assertEqual(r["unfit"], 3)
        self.assertEqual(r["unfit_pct"], 75.0)
        flagged = {f["id"]: f["problems"] for f in r["flagged"]}
        self.assertEqual(flagged["missing-1"], ["missing_information"])
        self.assertEqual(flagged["missing-2"], ["missing_information"])
        self.assertEqual(flagged["multi-1"],
                         ["multiple_defensible_answers"])
        self.assertNotIn("ok-1", flagged)

    def test_sample_is_deterministic(self):
        items = [{"id": f"i-{i}", "prompt": "q", "expected": "a"}
                 for i in range(50)]
        a = check_benchmark_fitness.audit(items, sample=10, seed=3)
        b = check_benchmark_fitness.audit(items, sample=10, seed=3)
        self.assertEqual(a, b)
        self.assertEqual(a["items_audited"], 10)


class TestProbabilistic(unittest.TestCase):
    def test_exact_ground_truth(self):
        tasks = {t["id"]: t for t in
                 check_probabilistic.generate_tasks(seed=0)}
        # Uniform(0,4): median exactly 2.0; the probability
        # task's x is the median, so P(X <= x) is exactly 0.5.
        self.assertAlmostEqual(tasks["uniform-pct-0"]["ground_truth"],
                               2.0, places=9)
        self.assertAlmostEqual(tasks["uniform-prob-0"]["ground_truth"],
                               0.5, places=9)
        # Exponential(rate .5): P(X <= ln2/.5) = 0.5 exactly.
        self.assertAlmostEqual(tasks["exponential-pct-0"]["ground_truth"],
                               1.3862943611198906, places=9)

    def test_tail_reported_separately_and_absolute_given(self):
        tasks = check_probabilistic.generate_tasks(seed=0)
        answers = {}
        rng = random.Random(7)
        for t in tasks:
            if t["type"] == "sampling":
                d = check_probabilistic.DISTS[t["distribution"]]
                p = t["params"]
                if t["distribution"] == "normal":
                    answers[t["id"]] = [rng.gauss(p["mu"], p["sigma"])
                                        for _ in range(t["n"])]
                elif t["distribution"] == "uniform":
                    answers[t["id"]] = [rng.uniform(p["a"], p["b"])
                                        for _ in range(t["n"])]
                else:
                    answers[t["id"]] = [rng.expovariate(p["rate"])
                                        for _ in range(t["n"])]
            else:
                answers[t["id"]] = t["ground_truth"]
        r = check_probabilistic.evaluate(tasks, answers)
        self.assertEqual(r["per_type_accuracy"]["percentile"], 1.0)
        self.assertEqual(r["per_type_accuracy"]["probability"], 1.0)
        self.assertIsNotNone(r["tail_accuracy"])
        self.assertIsNotNone(r["bulk_accuracy"])
        self.assertIsNotNone(r["absolute_accuracy"])

    def test_constant_sample_fails_sampling(self):
        tasks = [t for t in check_probabilistic.generate_tasks(seed=0)
                 if t["id"] == "normal-sample-0"]
        r = check_probabilistic.evaluate(
            tasks, {"normal-sample-0": [10.0] * 40})
        self.assertEqual(r["per_type_accuracy"]["sampling"], 0.0)

    def test_wrong_bulk_answer_scores_zero(self):
        tasks = [t for t in check_probabilistic.generate_tasks(seed=0)
                 if t["id"] == "uniform-pct-0"]
        r = check_probabilistic.evaluate(tasks, {"uniform-pct-0": 3.9})
        self.assertEqual(r["per_type_accuracy"]["percentile"], 0.0)


class TestBoundaryReview(unittest.TestCase):
    CANDIDATES = [
        {"id": "clear-pass", "score": 0.95,
         "checker_verdicts": ["pass", "pass"]},
        {"id": "near-line", "score": 0.52,
         "checker_verdicts": ["pass", "pass"]},
        {"id": "split", "score": 0.9,
         "checker_verdicts": ["pass", "fail"]},
    ]

    def test_only_boundary_cases_routed(self):
        self.assertEqual(
            boundary_review.route_for_review(self.CANDIDATES),
            ["near-line", "split"])

    def test_kappa_and_ceiling(self):
        reviewer = [("a", "a"), ("b", "b"), ("a", "a"), ("b", "a")]
        self.assertAlmostEqual(boundary_review.cohens_kappa(reviewer),
                               0.5, places=6)
        r = boundary_review.rubric_ceiling(reviewer, reviewer)
        self.assertTrue(r["at_ceiling"])
        self.assertFalse(r["reviewer_labels_reliable"])


class TestEloAnchor(unittest.TestCase):
    def test_concordant_ranking_anchors(self):
        ranking = ["a", "b", "c"]
        v = elo_anchor.anchored_promotion(ranking, ["a", "b", "c"])
        self.assertEqual(v["concordance"], 1.0)
        self.assertTrue(v["anchored"])

    def test_reversed_ranking_never_promotes(self):
        v = elo_anchor.anchored_promotion(["a", "b", "c"],
                                          ["c", "b", "a"])
        self.assertEqual(v["concordance"], 0.0)
        self.assertFalse(v["anchored"])

    def test_elo_orders_by_wins(self):
        ratings = elo_anchor.elo_ratings(
            [("a", "b"), ("a", "c"), ("b", "c")])
        self.assertEqual(elo_anchor.ranking_from_ratings(ratings),
                         ["a", "b", "c"])


class TestAcceptanceLog(unittest.TestCase):
    def test_rates_and_flag(self):
        events = ([{"checker": "leakage", "decision": "accepted"}] * 3
                  + [{"checker": "leakage", "decision": "corrected"}]
                  + [{"checker": "usage", "decision": "rejected"}] * 3
                  + [{"checker": "usage", "decision": "accepted"}])
        r = acceptance_log.acceptance_report(events)
        self.assertEqual(r["leakage"]["acceptance_rate"], 0.75)
        self.assertFalse(r["leakage"]["flagged_routinely_overridden"])
        self.assertEqual(r["usage"]["acceptance_rate"], 0.25)
        self.assertTrue(r["usage"]["flagged_routinely_overridden"])

    def test_unknown_decision_refused(self):
        with self.assertRaises(ValueError):
            acceptance_log.acceptance_report(
                [{"checker": "x", "decision": "shrugged"}])


class TestAggregationAudit(unittest.TestCase):
    def test_bound_and_relaxed_property_stated(self):
        kept = [{"identity": "gt:1", "votes": 4},
                {"identity": "gt:2", "votes": 2}]
        r = aggregation_audit.audit(kept, [], reps=4, coalition=1)
        self.assertEqual(r["manipulation_gain_bound"], 0.25)
        self.assertIn("coalition-proofness", r["relaxed_property"])
        # gt:2 sits exactly on the 0.5 line — flippable by one rep.
        self.assertEqual(r["flippable_identities"], ["gt:2"])

    def test_unanimous_entry_not_flippable_by_one(self):
        kept = [{"identity": "gt:1", "votes": 4}]
        r = aggregation_audit.audit(kept, [], reps=4, coalition=1)
        self.assertEqual(r["flippable_identities"], [])


if __name__ == "__main__":
    unittest.main()
