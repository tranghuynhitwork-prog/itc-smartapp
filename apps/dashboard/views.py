from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import get_user_model
from django.db.models import Count, DecimalField, F, Sum
from django.shortcuts import render
from django.utils import timezone
from django.views.generic import TemplateView

from apps.catalog.models import Product
from apps.core.mixins import PageTitleMixin
from apps.notices.services import get_public_notices
from apps.orders.models import Order, OrderItem


def home(request):
    latest_notices = get_public_notices(limit=3)
    return render(request, "dashboard/home.html", {"latest_notices": latest_notices})


class DashboardIndexView(LoginRequiredMixin, PageTitleMixin, TemplateView):
    template_name = "dashboard/index.html"
    page_title = "Bảng điều khiển"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["notices"] = get_public_notices(limit=5)
        public_notices = get_public_notices()
        context["notice_count"] = public_notices.count()
        context["user_count"] = get_user_model().objects.count()
        context["today_count"] = public_notices.filter(created_at__date=timezone.localdate()).count()

        money_field = DecimalField(max_digits=24, decimal_places=0)
        context["revenue"] = (
            OrderItem.objects.exclude(order__status=Order.Status.CANCELLED).aggregate(
                total=Sum(F("quantity") * F("unit_price"), output_field=money_field)
            )["total"]
            or Decimal("0")
        )
        context["order_count"] = Order.objects.count()
        context["product_count"] = Product.objects.active().count()
        context["status_rows"] = [
            {"label": Order.Status(row["status"]).label, "n": row["n"]}
            for row in Order.objects.values("status").annotate(n=Count("id")).order_by("status")
        ]
        context["top_products"] = Product.objects.with_sales().order_by("-sold", "pk")[:5]
        context["recent_orders"] = Order.objects.with_items().with_total()[:5]
        return context
