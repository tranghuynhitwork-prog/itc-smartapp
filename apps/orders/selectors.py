from django.db.models import Prefetch

from .models import Order, OrderItem


def order_list_queryset():
    return Order.objects.select_related("user").prefetch_related(
        Prefetch("items", queryset=OrderItem.objects.select_related("product").order_by("pk"))
    ).order_by("-created_at", "-pk")
