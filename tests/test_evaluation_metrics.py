from django.test import SimpleTestCase

from evaluation.metrics import (
    compute_skill_extraction_metrics,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)


class EvaluationMetricsTests(SimpleTestCase):
    def test_precision_and_recall_at_k_for_known_ranking(self):
        ranked = ["CAND-001", "CAND-003", "CAND-005", "CAND-010"]
        relevant = {"CAND-001", "CAND-003", "CAND-007"}

        self.assertAlmostEqual(precision_at_k(ranked, relevant, 3), 2 / 3)
        self.assertAlmostEqual(recall_at_k(ranked, relevant, 3), 2 / 3)
        self.assertAlmostEqual(precision_at_k(ranked, relevant, 10), 0.5)

    def test_ndcg_is_one_for_an_ideal_order(self):
        ranked = ["CAND-001", "CAND-002", "CAND-003"]
        relevance = {
            "CAND-001": 2,
            "CAND-002": 1,
            "CAND-003": 0,
        }

        self.assertAlmostEqual(ndcg_at_k(ranked, relevance, 3), 1.0)

    def test_skill_extraction_metrics_are_correct_for_known_labels(self):
        predicted = {"sql", "excel", "powerbi"}
        gold = {"sql", "powerbi", "python"}

        metrics = compute_skill_extraction_metrics(predicted, gold)

        self.assertAlmostEqual(metrics["precision"], 2 / 3)
        self.assertAlmostEqual(metrics["recall"], 2 / 3)
        self.assertAlmostEqual(metrics["f1"], 2 / 3)
