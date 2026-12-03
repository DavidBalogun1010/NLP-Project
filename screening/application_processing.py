import logging
from time import perf_counter

from django.db import transaction
from django.utils import timezone

from applications.models import Application, EvidenceRecord
from screening.document_parser import DocumentParseError, extract_document_text
from screening.evidence_extraction import extract_job_evidence
from screening.skill_dictionary import DICTIONARY_VERSION


logger = logging.getLogger(__name__)


def process_application(application):
    """Extract explicit evidence and persist no full resume text."""
    started_at = perf_counter()
    try:
        with application.resume.open("rb") as resume_file:
            text = extract_document_text(application.resume.name, resume_file)
        evidence = extract_job_evidence(text, application.job)
        status = Application.ExtractionStatus.PROCESSED
        error = ""
    except DocumentParseError as exc:
        evidence = []
        status = Application.ExtractionStatus.FAILED
        error = str(exc)
    except Exception as exc:
        logger.error(
            "Document processing failed for application_id=%s error_type=%s",
            application.pk,
            type(exc).__name__,
        )
        evidence = []
        status = Application.ExtractionStatus.FAILED
        error = "The document could not be processed. No evidence was extracted."

    extraction_time_ms = max(0, round((perf_counter() - started_at) * 1000))
    with transaction.atomic():
        application.evidence_records.all().delete()
        EvidenceRecord.objects.bulk_create(
            [
                EvidenceRecord(
                    application=application,
                    category=item.category,
                    criterion=item.criterion[:240],
                    status=item.status,
                    matched_phrase=item.matched_phrase[:240],
                    snippet=item.snippet[:200],
                    dictionary_version=DICTIONARY_VERSION,
                )
                for item in evidence
            ]
        )
        application.extraction_status = status
        application.extraction_error = error
        application.extraction_time_ms = extraction_time_ms
        application.extracted_at = timezone.now()
        application.save(
            update_fields=(
                "extraction_status",
                "extraction_error",
                "extraction_time_ms",
                "extracted_at",
            )
        )
    return application