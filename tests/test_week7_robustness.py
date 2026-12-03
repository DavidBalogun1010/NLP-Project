from django.test import SimpleTestCase

from evaluation.dataset import load_dataset
from evaluation.runner import (
    run_operational_evaluation,
    run_robustness_evaluation,
    run_weight_sensitivity,
)


class Week7RobustnessTests(SimpleTestCase):
    def test_operational_evaluation_reports_counts_and_timings(self):
        result = run_operational_evaluation()

        self.assertEqual(result["candidate_pairs"], 27)
        self.assertGreaterEqual(result["successful_pairs"], 27)
        self.assertEqual(result["failed_pairs"], 0)
        self.assertGreaterEqual(result["total_time_ms"], 0.0)
        self.assertGreaterEqual(result["mean_time_ms"], 0.0)

    def test_weight_sensitivity_runs_documented_alternatives(self):
        dataset = load_dataset()
        result = run_weight_sensitivity(dataset=dataset)

        self.assertIn("default", result)
        self.assertIn("skill_heavy", result)
        self.assertIn("similarity_heavy", result)
        self.assertGreater(len(result), 1)

    def test_robustness_covers_format_and_personal_detail_invariance(self):
        dataset = load_dataset()
        result = run_robustness_evaluation(dataset=dataset)

        self.assertIn("format_variants", result)
        self.assertIn("irrelevant_detail_invariance", result)
        self.assertIn("order_stability", result)
        self.assertIn("synonym_variants", result)

        self.assertTrue(result["format_variants"]["passed"])
        self.assertTrue(result["irrelevant_detail_invariance"]["passed"])
        self.assertTrue(result["order_stability"]["passed"])
