import io
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from applications.models import Application
from applications.export import _spreadsheet_safe, application_results_csv
from jobs.models import JobPost
from screening.review import score_applications_for_job, sort_review_rows
from tests.test_document_parser import make_pdf as make_extractable_pdf


User = get_user_model()


def make_pdf(name="synthetic.pdf", payload=None):
    if payload is None:
        return SimpleUploadedFile(
            name,
            make_extractable_pdf().read(),
            content_type="application/pdf",
        )
    return SimpleUploadedFile(name, payload, content_type="application/pdf")


def make_docx(name="synthetic.docx"):
    document = io.BytesIO()
    with ZipFile(document, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("word/document.xml", "<document/>")
    return SimpleUploadedFile(
        name,
        document.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


class ApplicantRegistrationTests(TestCase):
    def test_registration_creates_applicant_and_logs_them_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "synthetic-candidate",
                "password1": "Test-password-483!",
                "password2": "Test-password-483!",
            },
        )

        self.assertRedirects(response, reverse("accounts:applicant_dashboard"))
        applicant = User.objects.get(username="synthetic-candidate")
        self.assertEqual(applicant.role, User.Role.APPLICANT)
        self.assertEqual(self.client.get(reverse("accounts:applicant_dashboard")).status_code, 200)

    def test_registration_does_not_allow_role_escalation(self):
        self.client.post(
            reverse("accounts:register"),
            {
                "username": "cannot-be-hr",
                "password1": "Test-password-483!",
                "password2": "Test-password-483!",
                "role": User.Role.HR_ADMIN,
                "is_superuser": "on",
            },
        )

        applicant = User.objects.get(username="cannot-be-hr")
        self.assertEqual(applicant.role, User.Role.APPLICANT)
        self.assertFalse(applicant.is_superuser)


class ApplicationSubmissionTests(TestCase):
    def setUp(self):
        self.media_directory = tempfile.TemporaryDirectory()
        self.media_override = override_settings(MEDIA_ROOT=self.media_directory.name)
        self.media_override.enable()
        self.applicant = User.objects.create_user(
            username="synthetic-applicant",
            password="test-password-123",
            role=User.Role.APPLICANT,
        )
        self.other_applicant = User.objects.create_user(
            username="other-applicant",
            password="test-password-123",
            role=User.Role.APPLICANT,
        )
        self.hr_admin = User.objects.create_user(
            username="applications-hr",
            password="test-password-123",
            role=User.Role.HR_ADMIN,
        )
        self.job = JobPost.objects.create(
            title="Illustrative Data Analyst",
            description="Fictional research role.",
            required_skills="Python\nMicrosoft Excel",
            created_by=self.hr_admin,
        )

    def tearDown(self):
        self.media_override.disable()
        self.media_directory.cleanup()
        super().tearDown()

    def submit(self, file=None, **extra_data):
        self.client.force_login(self.applicant)
        data = {"synthetic_data_confirmation": "on", **extra_data}
        if file is not None:
            data["resume"] = file
        else:
            data["resume"] = make_pdf()
        return self.client.post(
            reverse("applications:submit", args=[self.job.pk]),
            data,
        )

    def test_valid_pdf_application_is_persisted_with_submitted_status(self):
        response = self.submit()

        self.assertRedirects(response, reverse("accounts:applicant_dashboard"))
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.assertEqual(application.status, Application.Status.SUBMITTED)
        self.assertTrue(application.synthetic_data_confirmed)
        self.assertEqual(application.extraction_status, Application.ExtractionStatus.PROCESSED)
        evidence = {item.criterion: item for item in application.evidence_records.all()}
        self.assertEqual(evidence["Python"].status, "found")
        self.assertEqual(evidence["Microsoft Excel"].status, "not_found")
        self.assertIn("Python", evidence["Python"].snippet)
        self.assertTrue(application.resume.storage.exists(application.resume.name))

    def test_valid_docx_application_is_accepted(self):
        response = self.submit(file=make_docx())

        self.assertRedirects(response, reverse("accounts:applicant_dashboard"))
        self.assertTrue(Application.objects.filter(applicant=self.applicant, job=self.job).exists())

    def test_duplicate_application_is_rejected(self):
        self.submit()
        response = self.submit()

        self.assertEqual(response.status_code, 409)
        self.assertEqual(Application.objects.filter(applicant=self.applicant, job=self.job).count(), 1)

    def test_application_requires_synthetic_data_confirmation(self):
        self.client.force_login(self.applicant)
        response = self.client.post(
            reverse("applications:submit", args=[self.job.pk]),
            {"resume": make_pdf()},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Application.objects.exists())
        self.assertContains(response, "This field is required.")

    def test_unsupported_extension_and_malformed_file_are_rejected(self):
        unsupported = self.submit(file=make_pdf("resume.txt"))
        self.assertEqual(unsupported.status_code, 200)
        self.assertFalse(Application.objects.exists())

        malformed = self.submit(file=make_pdf(payload=b"not really a PDF"))
        self.assertEqual(malformed.status_code, 200)
        self.assertFalse(Application.objects.exists())

    @override_settings(MAX_RESUME_SIZE_BYTES=16)
    def test_oversized_file_is_rejected(self):
        payload = b"%PDF-1.4\n" + b"x" * 100 + b"\n%%EOF"
        response = self.submit(file=make_pdf(payload=payload))

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Application.objects.exists())
        self.assertContains(response, "5 MB or smaller")

    def test_empty_file_is_rejected(self):
        response = self.submit(file=make_pdf(payload=b""))

        self.assertEqual(response.status_code, 200)
        self.assertFalse(Application.objects.exists())
        self.assertContains(response, "empty")

    def test_closed_job_cannot_receive_an_application(self):
        self.job.is_open = False
        self.job.save()
        self.client.force_login(self.applicant)

        response = self.client.post(
            reverse("applications:submit", args=[self.job.pk]),
            {"synthetic_data_confirmation": "on", "resume": make_pdf()},
        )

        self.assertEqual(response.status_code, 404)
        self.assertFalse(Application.objects.exists())

    def test_parser_failure_is_recorded_without_stopping_submission(self):
        response = self.submit(file=make_pdf(payload=b"%PDF-1.4\nbroken\n%%EOF"))

        self.assertRedirects(response, reverse("accounts:applicant_dashboard"))
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.assertEqual(application.extraction_status, Application.ExtractionStatus.FAILED)
        self.assertTrue(application.extraction_error)
        self.assertEqual(application.evidence_records.count(), 0)
        self.assertNotIn("full_text", {field.name for field in Application._meta.fields})

    def test_hr_can_inspect_extraction_evidence(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.client.force_login(self.hr_admin)

        response = self.client.get(
            reverse("applications:hr_evidence", args=[application.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Evidence found")
        self.assertContains(response, "Not found in document")
        self.assertContains(response, "CAND-")

    def test_applicant_cannot_inspect_hr_application_evidence(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.client.force_login(self.applicant)

        response = self.client.get(
            reverse("applications:hr_evidence", args=[application.pk])
        )

        self.assertEqual(response.status_code, 403)

    def test_only_hr_can_download_source_resume_as_attachment(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.client.force_login(self.hr_admin)

        response = self.client.get(
            reverse("applications:hr_resume", args=[application.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment;", response["Content-Disposition"])
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        b"".join(response.streaming_content)
        response.close()
        self.client.force_login(self.applicant)
        denied = self.client.get(reverse("applications:hr_resume", args=[application.pk]))
        self.assertEqual(denied.status_code, 403)

    def test_hr_can_manually_update_application_status(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.client.force_login(self.hr_admin)

        response = self.client.post(
            reverse("applications:update_status", args=[application.pk]),
            {"status": Application.Status.IN_REVIEW},
        )

        self.assertRedirects(
            response,
            reverse("applications:hr_evidence", args=[application.pk]),
        )
        application.refresh_from_db()
        self.assertEqual(application.status, Application.Status.IN_REVIEW)

    def test_unknown_application_status_is_rejected(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.client.force_login(self.hr_admin)

        response = self.client.post(
            reverse("applications:update_status", args=[application.pk]),
            {"status": "rejected"},
        )

        self.assertEqual(response.status_code, 400)
        application.refresh_from_db()
        self.assertEqual(application.status, Application.Status.SUBMITTED)

    def test_csv_export_compares_methods_and_excludes_resume_text_and_names(self):
        self.client.force_login(self.applicant)
        self.client.post(
            reverse("applications:submit", args=[self.job.pk]),
            {
                "synthetic_data_confirmation": "on",
                "resume": make_pdf(),
            },
        )
        self.client.force_login(self.hr_admin)

        response = self.client.get(reverse("applications:hr_job_export", args=[self.job.pk]))
        output = response.content.decode("utf-8-sig")

        self.assertEqual(response.status_code, 200)
        self.assertIn("keyword_baseline+structured_tfidf_cosine", output)
        self.assertIn("scoring_configuration", output)
        self.assertIn("CAND-", output)
        self.assertNotIn("synthetic-applicant", output)
        self.assertNotIn("Synthetic candidate with Python experience", output)
        self.assertNotIn("resume", output.lower())

    def test_proposed_and_keyword_sort_orders_are_stable(self):
        self.submit()
        first = Application.objects.get(applicant=self.applicant, job=self.job)
        second_user = self.other_applicant
        second_application = Application.objects.create(
            applicant=second_user,
            job=self.job,
            resume=make_pdf("second.pdf"),
            synthetic_data_confirmed=True,
        )
        from screening.application_processing import process_application

        process_application(second_application)
        rows = score_applications_for_job(self.job)

        proposed = sort_review_rows(rows, "proposed")
        keyword = sort_review_rows(rows, "keyword")

        self.assertEqual({row["application"].pk for row in proposed}, {first.pk, second_application.pk})
        self.assertEqual(
            [row["candidate_reference"] for row in proposed],
            [row["candidate_reference"] for row in sort_review_rows(rows, "proposed")],
        )
        self.assertEqual(len(keyword), 2)

    def test_scored_rows_sort_high_to_low_with_unscored_last_and_stable_ties(self):
        rows = [
            {"candidate_reference": "CAND-000003", "total_score": None, "keyword_score": None},
            {"candidate_reference": "CAND-000002", "total_score": 75, "keyword_score": 25},
            {"candidate_reference": "CAND-000001", "total_score": 75, "keyword_score": 80},
        ]

        proposed = sort_review_rows(rows, "proposed")
        keyword = sort_review_rows(rows, "keyword")

        self.assertEqual(
            [row["candidate_reference"] for row in proposed],
            ["CAND-000001", "CAND-000002", "CAND-000003"],
        )
        self.assertEqual(
            [row["candidate_reference"] for row in keyword],
            ["CAND-000001", "CAND-000002", "CAND-000003"],
        )

    def test_csv_user_strings_are_protected_from_spreadsheet_formulas(self):
        self.assertEqual(_spreadsheet_safe("=1+1"), "'=1+1")
        self.assertEqual(_spreadsheet_safe("  @SUM(A1:A2)"), "'  @SUM(A1:A2)")

    def test_review_table_shows_component_explanation(self):
        self.submit()
        self.client.force_login(self.hr_admin)

        response = self.client.get(reverse("applications:hr_job_review", args=[self.job.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Effective weights and score contributions")
        self.assertContains(response, "Evidence found")
        self.assertContains(response, "Mandatory eligibility evidence")
        self.assertContains(response, "weighted evidence")

    def test_job_criteria_edits_refresh_stored_evidence_before_rescoring(self):
        self.submit()
        application = Application.objects.get(applicant=self.applicant, job=self.job)
        self.assertTrue(application.evidence_records.filter(criterion="Python").exists())
        self.job.required_skills = "Data analysis"
        self.job.save()

        score_applications_for_job(self.job)

        self.assertFalse(application.evidence_records.filter(criterion="Python").exists())
        self.assertTrue(
            application.evidence_records.filter(criterion="Data analysis").exists()
        )

    def test_hr_review_page_is_role_protected(self):
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("applications:hr_job_review", args=[self.job.pk]))

        self.assertEqual(response.status_code, 403)

    def test_hr_cannot_submit_an_applicant_application(self):
        self.client.force_login(self.hr_admin)

        response = self.client.get(reverse("applications:submit", args=[self.job.pk]))

        self.assertEqual(response.status_code, 403)

    def test_applicant_dashboard_only_shows_their_own_applications(self):
        Application.objects.create(
            applicant=self.applicant,
            job=self.job,
            resume=make_pdf(),
            synthetic_data_confirmed=True,
        )
        other_job = JobPost.objects.create(
            title="Other illustrative role",
            description="Another synthetic role.",
            created_by=self.hr_admin,
        )
        Application.objects.create(
            applicant=self.other_applicant,
            job=other_job,
            resume=make_pdf("other.pdf"),
            synthetic_data_confirmed=True,
        )
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("accounts:applicant_dashboard"))

        self.assertContains(response, self.job.title)
        self.assertNotContains(response, other_job.title)

    def test_deleting_application_removes_stored_resume(self):
        application = Application.objects.create(
            applicant=self.applicant,
            job=self.job,
            resume=make_pdf(),
            synthetic_data_confirmed=True,
        )
        resume_storage = application.resume.storage
        resume_name = application.resume.name
        self.assertTrue(resume_storage.exists(resume_name))

        application.delete()

        self.assertFalse(resume_storage.exists(resume_name))