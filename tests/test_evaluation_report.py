from pathlib import Path

from django.test import SimpleTestCase

from evaluation.runner import evaluate_all_jobs
from evaluation.reporting import generate_summary_report


class EvaluationReportTests(SimpleTestCase):
    def test_generate_summary_report_returns_comparison(self):
        report = evaluate_all_jobs()
        summary = generate_summary_report(report)

        self.assertIn("dataset_version", summary)
        self.assertIn("comparison", summary)
        self.assertIn("baseline", summary["comparison"])
        self.assertIn("proposed", summary["comparison"])
        self.assertIn("jobs_evaluated", summary)

    def test_generate_summary_report_writes_files(self):
        output_dir = Path("./tmp_evaluation_summary")
        report = evaluate_all_jobs(output_dir=output_dir)
        summary = generate_summary_report(report, output_dir=output_dir)

        self.assertTrue((output_dir / "evaluation_summary.json").exists())
        self.assertTrue((output_dir / "evaluation_summary.md").exists())
        self.assertIn("comparison", summary)

        for child in output_dir.iterdir():
            if child.is_file():
                child.unlink()
        output_dir.rmdir()
