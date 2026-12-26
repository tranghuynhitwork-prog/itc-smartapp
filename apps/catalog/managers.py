from django.db import models
from django.db.models import Sum
from django.db.models.functions import Coalesce


class ProductQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def in_stock(self):
        return self.filter(stock__gt=0)

    def with_category(self):
        return self.select_related("category")

    def listing(self):
        return self.select_related("category").prefetch_related("tags")

    def with_sales(self):
        return self.annotate(sold=Coalesce(Sum("order_items__quantity"), 0))

    def cheaper_than(self, price):
        return self.filter(price__lt=price)
