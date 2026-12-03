"""Synthetic evaluation dataset package for the resume screening prototype."""

from .dataset import (
    DATASET_VERSION,
    SYNTHETIC_SEED,
    build_relevance_rubric,
    load_dataset,
    regenerate_dataset,
)
from .metrics import (
    compute_skill_extraction_metrics,
    evaluate_job_ranking,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)
from .reporting import generate_summary_report
from .runner import (
    evaluate_all_jobs,
    evaluate_job,
    run_evaluation,
    run_operational_evaluation,
    run_robustness_evaluation,
    run_weight_sensitivity,
)

__all__ = [
    "DATASET_VERSION",
    "SYNTHETIC_SEED",
    "build_relevance_rubric",
    "load_dataset",
    "regenerate_dataset",
    "precision_at_k",
    "recall_at_k",
    "ndcg_at_k",
    "compute_skill_extraction_metrics",
    "evaluate_job_ranking",
    "generate_summary_report",
    "evaluate_job",
    "evaluate_all_jobs",
    "run_evaluation",
    "run_operational_evaluation",
    "run_robustness_evaluation",
    "run_weight_sensitivity",
]
