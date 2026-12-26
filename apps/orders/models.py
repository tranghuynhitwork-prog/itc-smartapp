from decimal import Decimal

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from .managers import OrderQuerySet


class Order(TimeStampedModel):
    objects = OrderQuerySet.as_manager()

    class Status(models.TextChoices):
        NEW = "new", "Mới"
        PAID = "paid", "Đã thanh toán"
        SHIPPED = "shipped", "Đã gửi"
        COMPLETED = "completed", "Hoàn tất"
        CANCELLED = "cancelled", "Đã hủy"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    note = models.CharField("Ghi chú", max_length=255, blank=True)
    products = models.ManyToManyField(
        "catalog.Product", through="OrderItem", related_name="orders", blank=True
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Đơn hàng"
        verbose_name_plural = "Đơn hàng"
        indexes = [models.Index(fields=["status", "created_at"], name="orders_status_created_idx")]

    def __str__(self):
        return f"Đơn #{self.pk}"

    @property
    def total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal("0"))


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=12, decimal_places=0)

    class Meta:
        verbose_name = "Dòng đơn hàng"
        verbose_name_plural = "Dòng đơn hàng"
        constraints = [
            models.UniqueConstraint(fields=["order", "product"], name="orders_unique_order_product"),
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="orders_quantity_gt_0"),
            models.CheckConstraint(condition=models.Q(unit_price__gte=0), name="orders_unit_price_gte_0"),
        ]

    @property
    def subtotal(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.order} - {self.product}"


class SeedShopRun(models.Model):
    """Lưu ID dữ liệu do seed_shop tạo để có thể xóa đúng dữ liệu mẫu."""

    key = models.CharField(max_length=40, unique=True)
    records = models.JSONField(default=dict)
