from uuid import uuid4

from django.conf import settings
from django.db import models

from jobs.models import JobPost


def resume_upload_path(instance, filename):
    extension = filename.rsplit(".", 1)[-1].lower()
    return f"resumes/{uuid4().hex}.{extension}"


class Application(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted"
        IN_REVIEW = "in_review", "In review"
        REVIEWED = "reviewed", "Reviewed"

    class ExtractionStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PROCESSED = "processed", "Processed"
        FAILED = "failed", "Failed"

    applicant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    job = models.ForeignKey(
        JobPost,
        on_delete=models.PROTECT,
        related_name="applications",
    )
    resume = models.FileField(upload_to=resume_upload_path)
    synthetic_data_confirmed = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.SUBMITTED,
    )
    extraction_status = models.CharField(
        max_length=20,
        choices=ExtractionStatus.choices,
        default=ExtractionStatus.PENDING,
    )
    extraction_error = models.TextField(blank=True)
    extraction_time_ms = models.PositiveIntegerField(null=True, blank=True)
    extracted_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-submitted_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("applicant", "job"),
                name="unique_application_per_applicant_job",
            )
        ]

    def __str__(self):
        return f"Application {self.pk} for {self.job_id}"


class EvidenceRecord(models.Model):
    class Category(models.TextChoices):
        REQUIRED_SKILL = "required_skill", "Required skill"
        PREFERRED_SKILL = "preferred_skill", "Preferred skill"
        QUALIFICATION = "qualification", "Qualification"
        EXPERIENCE = "experience", "Experience"
        MANDATORY_CRITERION = "mandatory_criterion", "Mandatory criterion"

    class EvidenceStatus(models.TextChoices):
        FOUND = "found", "Evidence found"
        NOT_FOUND = "not_found", "Not found in document"

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="evidence_records",
    )
    category = models.CharField(max_length=32, choices=Category.choices)
    criterion = models.CharField(max_length=240)
    status = models.CharField(max_length=16, choices=EvidenceStatus.choices)
    matched_phrase = models.CharField(max_length=240, blank=True)
    snippet = models.CharField(max_length=200, blank=True)
    dictionary_version = models.CharField(max_length=20, blank=True)

    class Meta:
        ordering = ("category", "criterion")
        constraints = [
            models.UniqueConstraint(
                fields=("application", "category", "criterion"),
                name="unique_application_evidence_criterion",
            )
        ]

    def __str__(self):
        return f"{self.get_category_display()}: {self.criterion}"