from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from apps.notices.models import Notice


class DashboardViewTests(TestCase):
    def test_dashboard_requires_login_and_shows_five_latest_public_notices(self):
        response = self.client.get(reverse("dashboard:index"))

        self.assertRedirects(
            response,
            f'{reverse("accounts:login")}?next={reverse("dashboard:index")}',
        )

        user = get_user_model().objects.create_user(
            username="student",
            password="test-password",
        )
        self.client.force_login(user)

        notices = []
        for index in range(6):
            notice = Notice.objects.create(
                title=f"Notice {index}",
                content=f"Content {index}",
            )
            Notice.objects.filter(pk=notice.pk).update(
                created_at=timezone.now() + timedelta(minutes=index)
            )
            notices.append(notice)

        response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Notice 5")
        self.assertNotContains(response, "Notice 0")
        self.assertContains(
            response,
            f"<title>Bảng điều khiển - {response.context['SITE_NAME']}</title>",
            html=True,
        )
        self.assertEqual(response.context["page_title"], "Bảng điều khiển")
        self.assertEqual(response.context["notices"].count(), 5)

    def test_dashboard_query_count_and_shop_metrics(self):
        user = get_user_model().objects.create_user(
            username="staff_user",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(user)

        with self.assertNumQueries(12):
            response = self.client.get(reverse("dashboard:index"))

        self.assertEqual(response.status_code, 200)
        self.assertIn("revenue", response.context)
        self.assertIn("order_count", response.context)
        self.assertIn("product_count", response.context)
        self.assertIn("top_products", response.context)
        self.assertIn("recent_orders", response.context)
