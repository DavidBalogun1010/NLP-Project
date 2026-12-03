from applications.models import Application
from screening.application_processing import process_application
from screening.document_parser import DocumentParseError, extract_document_text
from screening.scoring import score_job_applications


def candidate_reference(application):
    return f"CAND-{application.applicant_id:06d}"


def score_applications_for_job(job, applications=None, weights=None):
    """Score a job's applications, reading CV text in memory only."""
    if applications is None:
        applications = list(
            Application.objects.filter(job=job)
            .select_related("applicant", "job")
            .prefetch_related("evidence_records")
        )
    else:
        applications = list(applications)

    document_texts = {}
    read_errors = {}
    for application in applications:
        if application.extracted_at is None or job.updated_at > application.extracted_at:
            process_application(application)
            application.refresh_from_db()
        if application.extraction_status != Application.ExtractionStatus.PROCESSED:
            read_errors[application.pk] = (
                application.extraction_error
                or "Document extraction failed; no relevance score was calculated."
            )
            continue
        try:
            with application.resume.open("rb") as resume_file:
                document_texts[application.pk] = extract_document_text(
                    application.resume.name,
                    resume_file,
                )
        except DocumentParseError as exc:
            read_errors[application.pk] = str(exc)
        except Exception:
            read_errors[application.pk] = (
                "The stored document could not be read; no relevance score was calculated."
            )

    scores = score_job_applications(job, applications, document_texts, weights)
    rows = []
    for application in applications:
        result = scores[application.pk]
        if application.pk in read_errors:
            result["unscored_reason"] = read_errors[application.pk]
        rows.append(
            {
                "application": application,
                "candidate_reference": candidate_reference(application),
                **result,
            }
        )
    return rows


def sort_review_rows(rows, method="proposed"):
    if method not in {"proposed", "keyword"}:
        method = "proposed"
    score_key = "total_score" if method == "proposed" else "keyword_score"
    return sorted(
        rows,
        key=lambda row: (
            row[score_key] is None,
            -(row[score_key] or 0),
            row["candidate_reference"],
        ),
    )