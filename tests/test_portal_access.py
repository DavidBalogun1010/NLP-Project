from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class PortalAccessTests(TestCase):
    def setUp(self):
        self.applicant = User.objects.create_user(
            username="demo-applicant",
            password="test-password-123",
            role=User.Role.APPLICANT,
        )
        self.hr_admin = User.objects.create_user(
            username="demo-hr",
            password="test-password-123",
            role=User.Role.HR_ADMIN,
        )

    def test_home_explains_synthetic_demo_scope(self):
        response = self.client.get(reverse("accounts:home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "synthetic")
        self.assertContains(response, "not used for live recruitment")

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("accounts:hr_dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('accounts:hr_dashboard')}",
        )

    def test_logout_redirects_to_home(self):
        self.client.force_login(self.applicant)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("accounts:home"))

    def test_applicant_can_only_open_applicant_dashboard(self):
        self.client.force_login(self.applicant)

        self.assertEqual(
            self.client.get(reverse("accounts:applicant_dashboard")).status_code,
            200,
        )
        self.assertEqual(self.client.get(reverse("accounts:hr_dashboard")).status_code, 403)

    def test_hr_admin_can_only_open_hr_dashboard(self):
        self.client.force_login(self.hr_admin)

        self.assertEqual(self.client.get(reverse("accounts:hr_dashboard")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("accounts:applicant_dashboard")).status_code,
            403,
        )

    def test_superuser_is_created_with_hr_role(self):
        superuser = User.objects.create_superuser(
            username="project-admin",
            email="admin@example.test",
            password="test-password-123",
        )

        self.assertEqual(superuser.role, User.Role.HR_ADMIN)