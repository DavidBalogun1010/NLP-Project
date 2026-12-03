import json
from pathlib import Path

from django.test import SimpleTestCase

from evaluation.runner import evaluate_all_jobs, evaluate_job


class EvaluationRunnerTests(SimpleTestCase):
    def test_evaluate_job_returns_rankings_and_metrics(self):
        result = evaluate_job("data-analyst")

        self.assertIn("job_id", result)
        self.assertIn("baseline", result)
        self.assertIn("proposed", result)
        self.assertIn("metrics", result)
        self.assertIn("baseline_ranking", result["baseline"])
        self.assertIn("proposed_ranking", result["proposed"])

    def test_evaluate_all_jobs_creates_report(self):
        output_dir = Path("./tmp_evaluation_report")
        result = evaluate_all_jobs(output_dir=output_dir)

        self.assertIn("jobs", result)
        self.assertIn("summary", result)
        self.assertTrue((output_dir / "evaluation_report.json").exists())

        with (output_dir / "evaluation_report.json").open("r", encoding="utf-8") as handle:
            payload = json.load(handle)

        self.assertIn("jobs", payload)
        self.assertIn("summary", payload)

        if output_dir.exists():
            for child in output_dir.iterdir():
                if child.is_file():
                    child.unlink()
            output_dir.rmdir()
