from decimal import Decimal

from django.db import models


class OrderQuerySet(models.QuerySet):
    def with_items(self):
        return self.select_related("user").prefetch_related("items__product")

    def with_total(self):
        revenue = models.ExpressionWrapper(
            models.F("items__quantity") * models.F("items__unit_price"),
            output_field=models.DecimalField(max_digits=24, decimal_places=0),
        )
        return self.annotate(total_amount=models.Sum(revenue, default=Decimal("0")))
