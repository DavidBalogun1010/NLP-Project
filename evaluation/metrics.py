from __future__ import annotations

import math
from typing import Iterable

RELEVANCE_GRADE_MAP = {
    "not_relevant": 0,
    "partially_relevant": 1,
    "highly_relevant": 2,
}


def _normalize_grade(value):
    if isinstance(value, str):
        return RELEVANCE_GRADE_MAP.get(value.casefold(), 0)
    return max(0, float(value))


def precision_at_k(ranked_ids, relevant_ids, k):
    """Return the proportion of the top-k ranked items that are relevant."""
    ranked = list(ranked_ids)[:k]
    if not ranked:
        return 0.0
    relevant = set(relevant_ids)
    hits = sum(item in relevant for item in ranked)
    return hits / len(ranked)


def recall_at_k(ranked_ids, relevant_ids, k):
    """Return the fraction of relevant items retrieved within the top-k candidates."""
    ranked = list(ranked_ids)[:k]
    relevant = set(relevant_ids)
    if not relevant:
        return 0.0
    hits = sum(item in relevant for item in ranked)
    return hits / len(relevant)


def ndcg_at_k(ranked_ids, relevance_by_id, k):
    """Compute NDCG@k using the explicit grade mapping from the rubric."""
    ranked = list(ranked_ids)[:k]
    if not ranked:
        return 0.0

    def dcg(items):
        total = 0.0
        for position, item in enumerate(items, start=1):
            grade = _normalize_grade(relevance_by_id.get(item, 0))
            total += ((2 ** grade) - 1) / math.log2(position + 1)
        return total

    ideal_relevance = sorted(
        (_normalize_grade(value) for value in relevance_by_id.values()),
        reverse=True,
    )[:k]
    if not ideal_relevance:
        return 0.0

    ideal_total = 0.0
    for position, grade in enumerate(ideal_relevance, start=1):
        ideal_total += ((2 ** grade) - 1) / math.log2(position + 1)

    if ideal_total == 0:
        return 0.0

    return dcg(ranked) / ideal_total


def compute_skill_extraction_metrics(predicted: Iterable[str], gold: Iterable[str]):
    """Return precision, recall, and F1 for a skill-extraction prediction set."""
    predicted_set = set(predicted)
    gold_set = set(gold)
    true_positives = len(predicted_set & gold_set)
    false_positives = len(predicted_set - gold_set)
    false_negatives = len(gold_set - predicted_set)

    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) else 0.0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0

    return {
        "tp": true_positives,
        "fp": false_positives,
        "fn": false_negatives,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def evaluate_job_ranking(ranked_ids, relevance_by_id, k=10):
    """Return the key ranking metrics for a single job's candidate ordering."""
    relevant_ids = {
        candidate_id
        for candidate_id, value in relevance_by_id.items()
        if _normalize_grade(value) > 0
    }
    return {
        "precision_at_k": precision_at_k(ranked_ids, relevant_ids, k),
        "recall_at_k": recall_at_k(ranked_ids, relevant_ids, k),
        "ndcg_at_k": ndcg_at_k(ranked_ids, relevance_by_id, k),
        "k": k,
        "relevant_count": len(relevant_ids),
    }
