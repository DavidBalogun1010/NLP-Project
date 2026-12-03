from __future__ import annotations

import json
from pathlib import Path


def _metric_snapshot(method_summary):
    return {
        "precision@5": method_summary.get("precision@5", 0.0),
        "precision@10": method_summary.get("precision@10", 0.0),
        "recall@5": method_summary.get("recall@5", 0.0),
        "recall@10": method_summary.get("recall@10", 0.0),
        "ndcg@5": method_summary.get("ndcg@5", 0.0),
        "ndcg@10": method_summary.get("ndcg@10", 0.0),
    }


def _build_comparison(summary):
    comparison = {}
    for method in ("baseline", "proposed"):
        comparison[method] = _metric_snapshot(summary.get(method, {}))
    return comparison


def generate_summary_report(report, output_dir=None):
    """Summarize a completed evaluation run into a machine-readable and human-readable report."""
    if report is None:
        raise ValueError("A report payload is required to generate a summary.")

    summary = {
        "dataset_version": report.get("dataset_version"),
        "seed": report.get("seed"),
        "jobs_evaluated": len(report.get("jobs", [])),
        "comparison": _build_comparison(report.get("summary", {})),
        "operational": report.get("operational", {}),
        "weight_sensitivity": report.get("weight_sensitivity", {}),
        "robustness": report.get("robustness", {}),
        "report_path": report.get("report_path"),
    }

    target_dir = Path(output_dir) if output_dir is not None else Path("reports")
    target_dir.mkdir(parents=True, exist_ok=True)

    json_path = target_dir / "evaluation_summary.json"
    markdown_path = target_dir / "evaluation_summary.md"

    with json_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)
        handle.write("\n")

    lines = [
        "# Evaluation Summary",
        "",
        f"- Dataset version: {summary['dataset_version']}",
        f"- Seed: {summary['seed']}",
        f"- Jobs evaluated: {summary['jobs_evaluated']}",
        "",
        "## Method comparison",
        "",
    ]
    for method in ("baseline", "proposed"):
        metric_values = summary["comparison"][method]
        lines.append(f"### {method}")
        for metric_name, value in metric_values.items():
            lines.append(f"- {metric_name}: {value:.4f}")
        lines.append("")

    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    summary["summary_files"] = {
        "json": str(json_path),
        "markdown": str(markdown_path),
    }
    return summary
