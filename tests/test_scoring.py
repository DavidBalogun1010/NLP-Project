from types import SimpleNamespace

from django.test import SimpleTestCase

from screening.config import SCORE_WEIGHTS, validate_score_weights
from screening.scoring import score_job_applications


class ScoringTests(SimpleTestCase):
    def setUp(self):
        self.job = SimpleNamespace(
            description="Python analyst with Microsoft Excel experience",
            required_skills="Python",
            preferred_skills="Microsoft Excel",
            qualifications="BSc",
            experience_criteria="data analysis",
            eligibility_rules="work authorization",
        )

    def application(self, pk, records, extraction_status="processed"):
        return SimpleNamespace(
            pk=pk,
            extraction_status=extraction_status,
            evidence_records=records,
        )

    def record(self, category, criterion, status):
        return SimpleNamespace(category=category, criterion=criterion, status=status)

    def test_default_weights_are_valid_and_total_score_is_explainable(self):
        validate_score_weights(SCORE_WEIGHTS)
        application = self.application(
            1,
            [
                self.record("required_skill", "Python", "found"),
                self.record("preferred_skill", "Microsoft Excel", "not_found"),
                self.record("qualification", "BSc", "found"),
                self.record("experience", "data analysis", "not_found"),
                self.record("mandatory_criterion", "work authorization", "not_found"),
            ],
        )

        result = score_job_applications(
            self.job,
            [application],
            {1: "Python analyst with BSc"},
        )[1]

        self.assertAlmostEqual(result["components"]["skills"], 200 / 3)
        self.assertEqual(result["components"]["qualifications"], 100)
        self.assertEqual(result["components"]["experience"], 0)
        self.assertEqual(len(result["eligibility_evidence"]), 1)
        self.assertEqual(result["eligibility_evidence"][0].status, "not_found")
        self.assertEqual(len(result["missing_evidence"]), 2)
        self.assertGreaterEqual(result["total_score"], 0)
        self.assertLessEqual(result["total_score"], 100)

    def test_weight_validation_rejects_negative_or_non_unit_weights(self):
        with self.assertRaises(ValueError):
            validate_score_weights({**SCORE_WEIGHTS, "skills": -0.1, "similarity": 0.65})
        with self.assertRaises(ValueError):
            validate_score_weights({**SCORE_WEIGHTS, "skills": 0.3})

    def test_undefined_components_are_omitted_and_active_weights_renormalize(self):
        job = SimpleNamespace(
            description="Python data",
            required_skills="",
            preferred_skills="",
            qualifications="",
            experience_criteria="",
            eligibility_rules="",
        )
        application = self.application(2, [])

        result = score_job_applications(job, [application], {2: "Python data"})[2]

        self.assertIsNone(result["components"]["skills"])
        self.assertIsNone(result["components"]["qualifications"])
        self.assertIsNone(result["components"]["experience"])
        self.assertAlmostEqual(result["total_score"], 100.0)
        self.assertEqual(result["active_weights"], {"similarity": 1.0})

    def test_failed_extraction_is_not_scored(self):
        application = self.application(3, [], extraction_status="failed")

        result = score_job_applications(self.job, [application], {3: "Python"})[3]

        self.assertIsNone(result["total_score"])
        self.assertIsNone(result["keyword_score"])
        self.assertIn("no relevance score", result["unscored_reason"])

    def test_scores_are_stable_when_application_order_changes(self):
        applications = [
            self.application(1, [self.record("required_skill", "Python", "found")]),
            self.application(2, [self.record("required_skill", "Python", "not_found")]),
        ]
        documents = {1: "Python data", 2: "unrelated cooking"}

        forward = score_job_applications(self.job, applications, documents)
        reverse = score_job_applications(self.job, list(reversed(applications)), documents)

        self.assertEqual(forward, reverse)