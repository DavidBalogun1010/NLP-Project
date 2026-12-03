from __future__ import annotations

import json
from pathlib import Path
from random import Random

DATASET_VERSION = "synthetic-v1"
SYNTHETIC_SEED = 20241116
DEFAULT_DATASET_DIR = Path(__file__).resolve().parents[1] / "data" / "synthetic"


def build_relevance_rubric():
    """Return the documented rubric used for independent relevance labeling."""
    return {
        "version": DATASET_VERSION,
        "rubric_name": "illustrative-job-relevance-rubric-v1",
        "reviewer_id": "synthetic-rubric-author",
        "selection_criteria": [
            "highly_relevant: clear evidence of most required skills, qualifications, and relevant experience for the job.",
            "partially_relevant: candidate shows some overlap with the role but missing core requirements or experience evidence.",
            "not_relevant: the candidate does not match the target job's core requirements or the document is unrelated to the role.",
        ],
        "labels": {
            "highly_relevant": "explicitly matches most required skills and requirements for the role",
            "partially_relevant": "some relevant overlap but does not satisfy the full role profile",
            "not_relevant": "insufficient or unrelated evidence for the specified role",
        },
    }


def _job_profiles():
    return [
        {
            "id": "data-analyst",
            "title": "Illustrative Data Analyst",
            "description": "Support internal reporting and data analysis for a local research and operations team.",
            "required_skills": ["SQL", "Excel", "Power BI", "Python", "data cleaning"],
            "preferred_skills": ["statistics", "A/B testing", "dashboarding"],
            "qualifications": ["Bachelor's degree in statistics, economics, computer science, or related field"],
            "experience": ["minimum 2 years of analytical work using spreadsheets and reporting tools"],
            "eligibility_rules": [
                "Must show evidence of SQL and Excel-based analysis.",
                "Must show a working understanding of data cleaning or reporting workflow.",
            ],
        },
        {
            "id": "it-support-officer",
            "title": "Illustrative IT Support Officer",
            "description": "Provide front-line support for desktop, networking, and user troubleshooting in a local office environment.",
            "required_skills": ["Windows support", "network troubleshooting", "hardware support", "IT support"],
            "preferred_skills": ["Active Directory", "Office 365", "ticketing systems"],
            "qualifications": ["HND or Bachelor's degree in IT or related field"],
            "experience": ["minimum 1 year of IT helpdesk or user support experience"],
            "eligibility_rules": [
                "Must show evidence of troubleshooting and user support work.",
                "Must show at least one network or hardware support example.",
            ],
        },
        {
            "id": "customer-service-officer",
            "title": "Illustrative Customer Service Officer",
            "description": "Handle customer inquiries, service issues, and issue logging for a public-facing service desk.",
            "required_skills": ["customer service", "communication", "CRM", "problem solving"],
            "preferred_skills": ["cash handling", "Excel", "call center support"],
            "qualifications": ["OND, Diploma, or equivalent experience in customer-facing service work"],
            "experience": ["minimum 1 year of customer service or front-office support work"],
            "eligibility_rules": [
                "Must show evidence of customer-facing service or support experience.",
                "Must demonstrate professional communication and issue handling.",
            ],
        },
    ]


def _candidate_profiles():
    return [
        {
            "id": "CAND-001",
            "target_job": "data-analyst",
            "cv_text": (
                "Data Analyst candidate with strong SQL, Excel, and Power BI skills. "
                "Experienced in data cleaning, KPI dashboards, and customer trend analysis. "
                "Uses Python for data validation and reporting. Bachelor of Science in Statistics. "
                "Worked in a reporting role for 3 years using Excel and SQL for monthly operational dashboards."
            ),
            "label": "highly_relevant",
        },
        {
            "id": "CAND-002",
            "target_job": "data-analyst",
            "cv_text": (
                "Analyst with SQL and Excel experience, occasional Power BI work, and data reporting. "
                "Reports budgets and monthly sales metrics for a retail team. Bachelor degree in Economics. "
                "Used Python in coursework and supported dashboard refresh tasks."
            ),
            "label": "partially_relevant",
        },
        {
            "id": "CAND-003",
            "target_job": "data-analyst",
            "cv_text": (
                "Graduate in marketing with experience in content strategy and social media. "
                "Strong communication but no evidence of SQL, Power BI, or statistical analysis."
            ),
            "label": "not_relevant",
        },
        {
            "id": "CAND-004",
            "target_job": "it-support-officer",
            "cv_text": (
                "IT Support Officer with Windows troubleshooting, hardware support, and network diagnostics. "
                "Handled user tickets, Active Directory resets, and Office 365 login issues. "
                "HND in Information Technology and 2 years of helpdesk experience in a busy office environment."
            ),
            "label": "highly_relevant",
        },
        {
            "id": "CAND-005",
            "target_job": "it-support-officer",
            "cv_text": (
                "Junior technician familiar with PC setup and printer support. Shows some troubleshooting and basic network setup. "
                "Bachelor in Computer Science with limited user support exposure and no strong ticketing evidence."
            ),
            "label": "partially_relevant",
        },
        {
            "id": "CAND-006",
            "target_job": "it-support-officer",
            "cv_text": (
                "Sales representative with customer outreach and account management experience. "
                "No evidence of hardware, troubleshooting, or IT support tasks."
            ),
            "label": "not_relevant",
        },
        {
            "id": "CAND-007",
            "target_job": "customer-service-officer",
            "cv_text": (
                "Customer Service Officer with strong front-office support, complaint handling, and CRM updates. "
                "Handles inbound calls, resolves service issues, and updates customer records in a ticketing system. "
                "Diploma in Business Administration and 2 years of customer support experience."
            ),
            "label": "highly_relevant",
        },
        {
            "id": "CAND-008",
            "target_job": "customer-service-officer",
            "cv_text": (
                "Customer service intern with communication and call handling experience. Works on customer queries and basic complaint logging. "
                "Has some sales support duties and a few CRM tasks but limited frontline responsibility."
            ),
            "label": "partially_relevant",
        },
        {
            "id": "CAND-009",
            "target_job": "customer-service-officer",
            "cv_text": (
                "Data entry clerk specializing in spreadsheet reporting and invoice reconciliation. "
                "No evidence of customer-facing support, complaint handling, or service desk work."
            ),
            "label": "not_relevant",
        },
    ]


def _label_candidate(candidate, job):
    if candidate["target_job"] == job["id"]:
        if candidate["label"] == "highly_relevant":
            return "highly_relevant"
        if candidate["label"] == "partially_relevant":
            return "partially_relevant"
    return "not_relevant"


def regenerate_dataset(seed=SYNTHETIC_SEED, output_dir=None):
    """Create the deterministic synthetic evaluation dataset and optionally write JSON files."""
    rng = Random(seed)

    jobs = _job_profiles()
    candidates = _candidate_profiles()
    rng.shuffle(candidates)

    labels = []
    for job in jobs:
        for candidate in candidates:
            labels.append(
                {
                    "candidate_id": candidate["id"],
                    "job_id": job["id"],
                    "relevance_label": _label_candidate(candidate, job),
                    "rubric_version": DATASET_VERSION,
                    "reviewer_id": "synthetic-rubric-author",
                    "notes": (
                        f"{candidate['id']} is {candidate['label']} for {job['id']} under the fixed rubric."
                    ),
                }
            )

    result = {
        "jobs": jobs,
        "candidates": candidates,
        "labels": labels,
        "metadata": {
            "seed": seed,
            "version": DATASET_VERSION,
            "rubric": build_relevance_rubric(),
        },
    }

    target_dir = Path(output_dir) if output_dir is not None else DEFAULT_DATASET_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    payloads = {
        "jobs.json": result["jobs"],
        "candidates.json": result["candidates"],
        "labels.json": result["labels"],
    }
    for filename, payload in payloads.items():
        path = target_dir / filename
        with path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")

    return result


def load_dataset(data_dir=None):
    """Load the dataset from disk if it exists, otherwise generate it deterministically."""
    target_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATASET_DIR
    jobs_path = target_dir / "jobs.json"
    candidates_path = target_dir / "candidates.json"
    labels_path = target_dir / "labels.json"

    if jobs_path.exists() and candidates_path.exists() and labels_path.exists():
        with jobs_path.open("r", encoding="utf-8") as handle:
            jobs = json.load(handle)
        with candidates_path.open("r", encoding="utf-8") as handle:
            candidates = json.load(handle)
        with labels_path.open("r", encoding="utf-8") as handle:
            labels = json.load(handle)
        return {
            "jobs": jobs,
            "candidates": candidates,
            "labels": labels,
            "metadata": {"version": DATASET_VERSION, "seed": SYNTHETIC_SEED},
        }

    return regenerate_dataset(seed=SYNTHETIC_SEED, output_dir=target_dir)
