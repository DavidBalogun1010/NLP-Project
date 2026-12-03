# Evaluation protocol

## Goal

This project uses a fixed, synthetic dataset to compare a simple keyword baseline against the structured TF-IDF and scoring workflow. The dataset is designed for reproducible evaluation and transparent result review.

## Dataset and labels

The evaluation dataset is stored in `data/synthetic/` and is generated from a fixed seed. The generation script lives in `evaluation/dataset.py`.

- `jobs.json`: illustrative job descriptions, required skills, preferred skills, qualifications, and eligibility rules.
- `candidates.json`: fictional candidate CV summaries with job-relevant and irrelevant wording.
- `labels.json`: independent labels created using a rubric that is defined before reviewing ranking outputs.

## Rubric version

The rubric version is `synthetic-v1` and uses three labels:

- `highly_relevant`
- `partially_relevant`
- `not_relevant`

A label record is stored with:

- `candidate_id`
- `job_id`
- `relevance_label`
- `rubric_version`
- `reviewer_id`
- `notes`

No system-generated score is stored in the label records. The labels remain independent from the algorithm under test.

## Reproducibility

To regenerate the dataset:

```powershell
cd "c:\Users\DELL\Desktop\NLP Project"
.\.venv\Scripts\python.exe -c "from evaluation.dataset import regenerate_dataset; regenerate_dataset(); print('synthetic dataset ready')"
```

The same seed should always produce the same jobs, candidate records, and label assignments.

Run the full Week 7 experiment and write JSON/Markdown summaries with:

```powershell
cd "c:\Users\DELL\Desktop\NLP Project"
.\.venv\Scripts\python.exe -c "from evaluation.runner import evaluate_all_jobs; from evaluation.reporting import generate_summary_report; report=evaluate_all_jobs(output_dir='reports'); generate_summary_report(report, output_dir='reports')"
```

The generated report includes ranking metrics, timing/failure counts, three documented weight configurations, and deterministic robustness checks for formatting, aliases, irrelevant labeled details, and candidate order.

The dataset is fixed at seed `20241116`. The current synthetic set is a 3-job, 9-candidate demonstration, not a statistically established or real-world recruitment sample.

## Research boundary

This is a synthetic, local-first prototype. The data is intended for controlled experiments and explanation of the scoring pipeline, not for live recruitment decisions or production deployment.
