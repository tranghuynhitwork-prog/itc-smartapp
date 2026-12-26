from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import (
    Avg, Case, Count, DecimalField, ExpressionWrapper, F, OuterRef, Q, Subquery, Sum, Value, When,
)
from django.db.models.functions import TruncMonth

from apps.catalog.models import Category, Product
from .models import Order, OrderItem


def line_revenue():
    return ExpressionWrapper(
        F("quantity") * F("unit_price"),
        output_field=DecimalField(max_digits=24, decimal_places=0),
    )


def category_product_counts():
    return Category.objects.annotate(product_count=Count("products")).order_by("name", "pk")


def revenue_by_category():
    return (
        OrderItem.objects.filter(order__status=Order.Status.COMPLETED)
        .values("product__category_id", "product__category__name")
        .annotate(revenue=Sum(line_revenue()))
        .order_by("-revenue", "product__category_id")
    )


def top_customers():
    revenue = ExpressionWrapper(
        F("orders__items__quantity") * F("orders__items__unit_price"),
        output_field=DecimalField(max_digits=24, decimal_places=0),
    )
    latest = Order.objects.filter(
        user_id=OuterRef("pk"), status=Order.Status.COMPLETED
    ).order_by("-created_at", "-pk")
    return (
        get_user_model().objects.annotate(
            spent=Sum(revenue, filter=Q(orders__status=Order.Status.COMPLETED), default=Decimal("0"))
        )
        .annotate(last_order_id=Subquery(latest.values("pk")[:1]))
        .filter(spent__gt=0)
        .order_by("-spent", "pk")[:5]
    )


def top_selling_products():
    return (
        OrderItem.objects.filter(order__status=Order.Status.COMPLETED)
        .values("product_id", "product__name")
        .annotate(quantity_sold=Sum("quantity"))
        .order_by("-quantity_sold", "product_id")[:10]
    )


def average_product_ratings():
    return (
        Product.objects.filter(reviews__isnull=False)
        .annotate(avg_rating=Avg("reviews__rating"))
        .order_by("-avg_rating", "pk")
    )


def products_by_stock_level():
    return Product.objects.annotate(
        stock_level=Case(
            When(stock=0, then=Value("out")),
            When(stock__lt=5, then=Value("low")),
            default=Value("available"),
        )
    ).order_by("name", "pk")


def monthly_revenue():
    return (
        OrderItem.objects.filter(order__status=Order.Status.COMPLETED)
        .annotate(month=TruncMonth("order__created_at"))
        .values("month")
        .annotate(revenue=Sum(line_revenue(), default=Decimal("0")))
        .order_by("month")
    )
