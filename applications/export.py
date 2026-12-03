import csv

from django.http import HttpResponse

from screening.config import SCORE_CONFIGURATION, SCORE_WEIGHTS
from screening.review import score_applications_for_job


def _spreadsheet_safe(value):
    value = "" if value is None else str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def _evidence_summary(records):
    return "; ".join(
        f"{record.get_status_display()}: {record.criterion}"
        for record in records
    )


def application_results_csv(job):
    """Export both methods and evidence, excluding names and document text."""
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="job-{job.pk}-applications.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(
        (
            "candidate_reference",
            "job_reference",
            "method",
            "scoring_configuration",
            "weights",
            "keyword_baseline_score",
            "skills_score",
            "qualifications_score",
            "experience_score",
            "similarity_score",
            "total_relevance_score",
            "eligibility_evidence",
            "matched_evidence",
            "missing_evidence",
            "application_status",
            "extraction_status",
            "processing_error",
            "processing_time_ms",
        )
    )
    rows = score_applications_for_job(job)
    for row in rows:
        application = row["application"]
        components = row["components"]
        writer.writerow(
            _spreadsheet_safe(value)
            for value in (
                row["candidate_reference"],
                f"JOB-{job.pk:05d}",
                "keyword_baseline+structured_tfidf_cosine",
                SCORE_CONFIGURATION,
                ";".join(f"{name}={value:.2f}" for name, value in SCORE_WEIGHTS.items()),
                _format_score(row["keyword_score"]),
                _format_score(components["skills"]),
                _format_score(components["qualifications"]),
                _format_score(components["experience"]),
                _format_score(components["similarity"]),
                _format_score(row["total_score"]),
                _evidence_summary(row["eligibility_evidence"]),
                _evidence_summary(row["matched_evidence"]),
                _evidence_summary(row["missing_evidence"]),
                application.get_status_display(),
                application.get_extraction_status_display(),
                row["unscored_reason"],
                application.extraction_time_ms,
            )
        )
    return response


def _format_score(score):
    return "" if score is None else f"{score:.2f}"