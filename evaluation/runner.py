from __future__ import annotations

import json
import re
import time
from pathlib import Path
from statistics import mean, median
from types import SimpleNamespace

from evaluation.dataset import load_dataset
from evaluation.metrics import (
    evaluate_job_ranking,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)
from screening.evidence_extraction import extract_job_evidence
from screening.matching import job_matching_text, keyword_baseline, tfidf_cosine_scores


def _job_lookup(dataset):
    return {job["id"]: job for job in dataset["jobs"]}


def _job_object(job):
    if hasattr(job, "description"):
        return job
    return SimpleNamespace(
        description=job["description"],
        required_skills="\n".join(job.get("required_skills", [])),
        preferred_skills="\n".join(job.get("preferred_skills", [])),
        qualifications="\n".join(job.get("qualifications", [])),
        experience_criteria="\n".join(job.get("experience", [])),
        eligibility_rules="\n".join(job.get("eligibility_rules", [])),
        title=job["title"],
        id=job["id"],
    )


def _candidate_texts_for_job(job_id, dataset):
    return {
        candidate["id"]: candidate["cv_text"]
        for candidate in dataset["candidates"]
        if candidate["target_job"] == job_id
    }


def _relevance_lookup(job_id, dataset):
    relevance = {}
    for record in dataset["labels"]:
        if record["job_id"] == job_id:
            relevance[record["candidate_id"]] = record["relevance_label"]
    return relevance


def _baseline_ranking(job, candidate_texts):
    scores = {}
    for candidate_id, text in candidate_texts.items():
        result = keyword_baseline(job, text)
        value = result[0] if isinstance(result, tuple) else 0.0
        scores[candidate_id] = float(value) if value is not None else 0.0
    return [
        candidate_id
        for candidate_id, _ in sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    ], scores


def _proposed_ranking(job, candidate_texts):
    if not candidate_texts:
        return [], {}
    scores = tfidf_cosine_scores(job_matching_text(job), candidate_texts)
    ranked = [
        candidate_id
        for candidate_id, _ in sorted(scores.items(), key=lambda item: (-(item[1] or 0.0), item[0]))
    ]
    return ranked, {candidate_id: (score or 0.0) for candidate_id, score in scores.items()}


def _rank_metrics(ranked_ids, relevance_lookup, k_values=(5, 10)):
    metrics = {}
    for k in k_values:
        relevant_ids = {
            candidate_id
            for candidate_id, value in relevance_lookup.items()
            if value in {"highly_relevant", "partially_relevant"}
        }
        metrics[f"precision@{k}"] = precision_at_k(ranked_ids, relevant_ids, k)
        metrics[f"recall@{k}"] = recall_at_k(ranked_ids, relevant_ids, k)
        metrics[f"ndcg@{k}"] = ndcg_at_k(ranked_ids, {candidate_id: value for candidate_id, value in relevance_lookup.items()}, k)
    return metrics


def evaluate_job(job_id, dataset=None):
    """Evaluate one illustrative job against the fixed synthetic labels."""
    dataset = load_dataset() if dataset is None else dataset
    jobs = _job_lookup(dataset)
    job = jobs.get(job_id)
    if job is None:
        raise ValueError(f"Unknown job identifier: {job_id}")

    job_record = _job_object(job)
    candidate_texts = _candidate_texts_for_job(job_id, dataset)
    relevance_lookup = _relevance_lookup(job_id, dataset)

    baseline_ranking, baseline_scores = _baseline_ranking(job_record, candidate_texts)
    proposed_ranking, proposed_scores = _proposed_ranking(job_record, candidate_texts)

    return {
        "job_id": job_id,
        "title": job["title"],
        "baseline": {
            "ranking": baseline_ranking,
            "baseline_ranking": baseline_ranking,
            "scores": baseline_scores,
        },
        "proposed": {
            "ranking": proposed_ranking,
            "proposed_ranking": proposed_ranking,
            "scores": proposed_scores,
        },
        "relevance_lookup": relevance_lookup,
        "metrics": {
            "baseline": _rank_metrics(baseline_ranking, relevance_lookup),
            "proposed": _rank_metrics(proposed_ranking, relevance_lookup),
        },
    }


def evaluate_all_jobs(output_dir=None, dataset=None):
    """Evaluate every synthetic job and optionally persist a JSON report."""
    dataset = load_dataset() if dataset is None else dataset
    job_results = [evaluate_job(job["id"], dataset=dataset) for job in dataset["jobs"]]

    summary = {}
    for method in ("baseline", "proposed"):
        pairs = [result["metrics"][method] for result in job_results]
        summary[method] = {
            "precision@5": mean(item["precision@5"] for item in pairs),
            "precision@10": mean(item["precision@10"] for item in pairs),
            "recall@5": mean(item["recall@5"] for item in pairs),
            "recall@10": mean(item["recall@10"] for item in pairs),
            "ndcg@5": mean(item["ndcg@5"] for item in pairs),
            "ndcg@10": mean(item["ndcg@10"] for item in pairs),
        }

    report = {
        "dataset_version": dataset["metadata"].get("version"),
        "seed": dataset["metadata"].get("seed"),
        "jobs": job_results,
        "summary": summary,
        "operational": run_operational_evaluation(dataset=dataset),
        "weight_sensitivity": run_weight_sensitivity(dataset=dataset),
        "robustness": run_robustness_evaluation(dataset=dataset),
    }

    if output_dir is not None:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        report_path = output_path / "evaluation_report.json"
        with report_path.open("w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        report["report_path"] = str(report_path)

    return report


def run_operational_evaluation(dataset=None):
    """Measure synthetic candidate-pair processing counts and timing without storing document text."""
    dataset = load_dataset() if dataset is None else dataset
    started = time.perf_counter()
    pair_times = []
    successful = 0
    failed = 0

    candidate_pairs = len(dataset["labels"])
    try:
        evaluate_all_jobs(dataset=dataset)
        job_count = max(len(dataset["jobs"]), 1)
        elapsed_ms = (time.perf_counter() - started) * 1000
        pair_times.extend(elapsed_ms / job_count for _ in range(candidate_pairs))
        successful = candidate_pairs
    except Exception:
        failed = candidate_pairs

    total_ms = (time.perf_counter() - started) * 1000
    candidate_pairs = len(dataset["labels"])
    return {
        "candidate_pairs": candidate_pairs,
        "successful_pairs": successful,
        "failed_pairs": failed,
        "success_rate": successful / candidate_pairs if candidate_pairs else 0.0,
        "failure_rate": failed / candidate_pairs if candidate_pairs else 0.0,
        "total_time_ms": total_ms,
        "mean_time_ms": mean(pair_times) if pair_times else 0.0,
        "median_time_ms": median(pair_times) if pair_times else 0.0,
    }


def _component_evidence_score(records, categories, weights=None):
    selected = [record for record in records if record.category in categories]
    if not selected:
        return None
    if weights is None:
        return sum(record.status == "found" for record in selected) / len(selected) * 100

    denominator = sum(weights[record.category] for record in selected)
    numerator = sum(weights[record.category] for record in selected if record.status == "found")
    return numerator / denominator * 100 if denominator else None


def _sensitivity_score(job, candidate_text, similarity, weights):
    records = extract_job_evidence(candidate_text, job)
    skills = _component_evidence_score(
        records,
        {"required_skill", "preferred_skill"},
        {"required_skill": 2, "preferred_skill": 1},
    )
    qualifications = _component_evidence_score(records, {"qualification"})
    experience = _component_evidence_score(records, {"experience"})

    components = {
        "skills": skills,
        "qualifications": qualifications,
        "experience": experience,
        "similarity": similarity,
    }
    active = {name: value for name, value in components.items() if value is not None}
    active_weight = sum(weights[name] for name in active)
    if not active_weight:
        return None
    return sum(weights[name] * value for name, value in active.items()) / active_weight


def run_weight_sensitivity(dataset=None):
    """Compare fixed illustrative weight configurations without selecting a winner automatically."""
    dataset = load_dataset() if dataset is None else dataset
    configurations = {
        "default": {"skills": 0.40, "qualifications": 0.25, "experience": 0.20, "similarity": 0.15},
        "skill_heavy": {"skills": 0.55, "qualifications": 0.20, "experience": 0.15, "similarity": 0.10},
        "similarity_heavy": {"skills": 0.30, "qualifications": 0.20, "experience": 0.15, "similarity": 0.35},
    }
    results = {}

    for name, weights in configurations.items():
        job_summaries = []
        for job_record in dataset["jobs"]:
            job = _job_object(job_record)
            candidates = {
                candidate["id"]: candidate["cv_text"]
                for candidate in dataset["candidates"]
                if candidate["target_job"] == job_record["id"]
            }
            similarities = tfidf_cosine_scores(job_matching_text(job), candidates)
            scores = {
                candidate_id: _sensitivity_score(job, text, similarities[candidate_id], weights)
                for candidate_id, text in candidates.items()
            }
            ranking = [
                candidate_id
                for candidate_id, _ in sorted(
                    scores.items(),
                    key=lambda item: (-(item[1] or 0.0), item[0]),
                )
            ]
            relevance = _relevance_lookup(job_record["id"], dataset)
            ndcg = ndcg_at_k(ranking, relevance, 5)
            job_summaries.append({"job_id": job_record["id"], "ranking": ranking, "ndcg@5": ndcg})
        results[name] = {
            "weights": weights,
            "jobs": job_summaries,
            "mean_ndcg@5": mean(item["ndcg@5"] for item in job_summaries),
        }

    return results


def run_robustness_evaluation(dataset=None):
    """Run deterministic robustness probes for formatting, aliases, irrelevant details, and order stability."""
    dataset = load_dataset() if dataset is None else dataset
    job_record = dataset["jobs"][0]
    job = _job_object(job_record)
    candidate = next(item for item in dataset["candidates"] if item["target_job"] == job_record["id"])

    base_text = candidate["cv_text"]
    compact_text = re.sub(r"\s+", " ", base_text)
    formatted_text = re.sub(r"\s+", "\n", re.sub(r"\s+", " ", base_text))
    format_documents = {candidate["id"]: compact_text}
    variant_documents = {candidate["id"]: formatted_text}
    format_scores = tfidf_cosine_scores(job_matching_text(job), format_documents)
    variant_format_scores = tfidf_cosine_scores(job_matching_text(job), variant_documents)

    clean_text = "Data analyst experience with SQL, Excel, and Power BI."
    detail_text = clean_text + "\nName: Fictional Person\nAddress: 100 Synthetic Street"
    clean_scores = tfidf_cosine_scores(job_matching_text(job), {"CAND-CLEAN": clean_text})
    detail_scores = tfidf_cosine_scores(job_matching_text(job), {"CAND-CLEAN": detail_text})

    documents = {
        item["id"]: item["cv_text"]
        for item in dataset["candidates"]
        if item["target_job"] == job_record["id"]
    }
    forward_ranking, _ = _proposed_ranking(job, documents)
    reverse_documents = dict(reversed(list(documents.items())))
    reverse_ranking, _ = _proposed_ranking(job, reverse_documents)

    synonym_text = base_text.replace("Microsoft Excel", "MS Excel").replace("Excel", "MS Excel")
    synonym_before = extract_job_evidence(base_text, job)
    synonym_after = extract_job_evidence(synonym_text, job)
    synonym_found_before = {record.criterion for record in synonym_before if record.status == "found"}
    synonym_found_after = {record.criterion for record in synonym_after if record.status == "found"}

    return {
        "format_variants": {
            "passed": abs((format_scores[candidate["id"]] or 0.0) - (variant_format_scores[candidate["id"]] or 0.0)) < 1e-9,
            "base_score": format_scores[candidate["id"]],
            "variant_score": variant_format_scores[candidate["id"]],
        },
        "irrelevant_detail_invariance": {
            "passed": abs((clean_scores["CAND-CLEAN"] or 0.0) - (detail_scores["CAND-CLEAN"] or 0.0)) < 1e-9,
            "base_score": clean_scores["CAND-CLEAN"],
            "variant_score": detail_scores["CAND-CLEAN"],
        },
        "order_stability": {
            "passed": forward_ranking == reverse_ranking,
            "forward_ranking": forward_ranking,
            "reverse_ranking": reverse_ranking,
        },
        "synonym_variants": {
            "passed": synonym_found_before == synonym_found_after,
            "found_before": sorted(synonym_found_before),
            "found_after": sorted(synonym_found_after),
        },
    }


def run_evaluation(output_dir=None):
    """Backward-compatible alias for the experiment runner."""
    return evaluate_all_jobs(output_dir=output_dir)


if __name__ == "__main__":
    output = run_evaluation(output_dir="reports")
    print(json.dumps({"jobs": len(output["jobs"]), "summary": output["summary"]}, indent=2))
