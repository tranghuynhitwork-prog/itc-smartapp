from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AuthenticationViewTests(TestCase):
    def test_login_and_logout_views(self):
        login_page = self.client.get(reverse("accounts:login"))
        self.assertContains(
            login_page,
            f"<title>Đăng nhập - {settings.SITE_NAME}</title>",
            html=True,
        )
        self.assertEqual(login_page.context["SUPPORT_EMAIL"], settings.SUPPORT_EMAIL)

        user = get_user_model().objects.create_user(
            username="student",
            password="test-password",
        )

        login_response = self.client.post(
            reverse("accounts:login"),
            {"username": user.username, "password": "test-password"},
        )
        self.assertRedirects(login_response, reverse("dashboard:index"))

        logout_response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_response, reverse("accounts:login"))
