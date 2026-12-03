import json
import shutil
from pathlib import Path

from django.test import SimpleTestCase

from evaluation.dataset import (
    DATASET_VERSION,
    SYNTHETIC_SEED,
    build_relevance_rubric,
    load_dataset,
    regenerate_dataset,
)


class SyntheticDatasetTests(SimpleTestCase):
    def test_relevance_rubric_is_defined_before_comparing_methods(self):
        rubric = build_relevance_rubric()

        self.assertEqual(rubric["version"], DATASET_VERSION)
        self.assertIn("highly_relevant", rubric["labels"])
        self.assertIn("partially_relevant", rubric["labels"])
        self.assertIn("not_relevant", rubric["labels"])
        self.assertIn("selection_criteria", rubric)

    def test_dataset_regeneration_is_reproducible(self):
        first = regenerate_dataset(seed=SYNTHETIC_SEED)
        second = regenerate_dataset(seed=SYNTHETIC_SEED)

        self.assertEqual(first["jobs"], second["jobs"])
        self.assertEqual(first["candidates"], second["candidates"])
        self.assertEqual(first["labels"], second["labels"])

    def test_dataset_is_separate_from_system_scores(self):
        dataset = load_dataset()

        for item in dataset["labels"]:
            self.assertNotIn("system_score", item)
            self.assertIn("relevance_label", item)
            self.assertIn("candidate_id", item)
            self.assertIn("job_id", item)

    def test_dataset_includes_illustrative_jobs_and_candidate_pairs(self):
        dataset = load_dataset()
        job_ids = {job["id"] for job in dataset["jobs"]}

        self.assertTrue(job_ids)
        self.assertIn("data-analyst", job_ids)
        self.assertIn("it-support-officer", job_ids)
        self.assertIn("customer-service-officer", job_ids)

        self.assertGreaterEqual(len(dataset["candidates"]), 9)
        self.assertGreaterEqual(len(dataset["labels"]), 9)

    def test_dataset_files_are_json_serializable_and_writable(self):
        temp_dir = Path("./tmp_synthetic_dataset_test")
        result = regenerate_dataset(seed=42, output_dir=temp_dir)

        self.assertIn("jobs", result)
        self.assertTrue((temp_dir / "jobs.json").exists())
        self.assertTrue((temp_dir / "candidates.json").exists())
        self.assertTrue((temp_dir / "labels.json").exists())

        for json_path in [
            temp_dir / "jobs.json",
            temp_dir / "candidates.json",
            temp_dir / "labels.json",
        ]:
            with json_path.open("r", encoding="utf-8") as handle:
                json.load(handle)

        shutil.rmtree(temp_dir)
