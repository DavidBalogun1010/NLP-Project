from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from jobs.models import JobPost


User = get_user_model()


class JobPortalTests(TestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            username="job-applicant",
            password="test-password-123",
            role=User.Role.APPLICANT,
        )
        self.hr_admin = User.objects.create_user(
            username="job-hr",
            password="test-password-123",
            role=User.Role.HR_ADMIN,
        )
        self.open_job = JobPost.objects.create(
            title="Illustrative Data Analyst",
            description="Fictional research role.",
            required_skills="Python\nData analysis",
            created_by=self.hr_admin,
        )
        self.closed_job = JobPost.objects.create(
            title="Closed Illustrative Role",
            description="Not open to applicants.",
            is_open=False,
            created_by=self.hr_admin,
        )

    def test_applicant_sees_only_open_jobs(self):
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("jobs:open_list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.open_job.title)
        self.assertNotContains(response, self.closed_job.title)

    def test_applicant_can_view_open_job_details(self):
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("jobs:open_detail", args=[self.open_job.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Required skills")
        self.assertContains(response, "Fictional research role.")
        self.assertContains(response, "Apply with a synthetic CV")

    def test_closed_job_details_are_not_available_to_applicants(self):
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("jobs:open_detail", args=[self.closed_job.pk]))

        self.assertEqual(response.status_code, 404)

    def test_hr_can_create_job_post(self):
        self.client.force_login(self.hr_admin)

        response = self.client.post(
            reverse("jobs:create"),
            {
                "title": "Illustrative Support Officer",
                "description": "A fictional role for testing.",
                "required_skills": "Customer support\nCommunication",
                "preferred_skills": "Ticketing systems",
                "qualifications": "",
                "experience_criteria": "",
                "eligibility_rules": "",
                "is_open": "on",
            },
        )

        self.assertRedirects(response, reverse("jobs:manage_list"))
        created_job = JobPost.objects.get(title="Illustrative Support Officer")
        self.assertEqual(created_job.created_by, self.hr_admin)
        self.assertTrue(created_job.is_open)

    def test_hr_can_close_a_job(self):
        self.client.force_login(self.hr_admin)

        response = self.client.post(
            reverse("jobs:edit", args=[self.open_job.pk]),
            {
                "title": self.open_job.title,
                "description": self.open_job.description,
                "required_skills": self.open_job.required_skills,
                "preferred_skills": "",
                "qualifications": "",
                "experience_criteria": "",
                "eligibility_rules": "",
            },
        )

        self.assertRedirects(response, reverse("jobs:manage_list"))
        self.open_job.refresh_from_db()
        self.assertFalse(self.open_job.is_open)

    def test_applicant_cannot_manage_jobs(self):
        self.client.force_login(self.applicant)

        response = self.client.get(reverse("jobs:manage_list"))

        self.assertEqual(response.status_code, 403)

    def test_hr_cannot_open_applicant_catalogue(self):
        self.client.force_login(self.hr_admin)

        response = self.client.get(reverse("jobs:open_list"))

        self.assertEqual(response.status_code, 403)

    def test_anonymous_users_must_log_in_to_browse_jobs(self):
        response = self.client.get(reverse("jobs:open_list"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('jobs:open_list')}",
        )