from django.core.management.base import BaseCommand
from django.db import connection

from apps.orders.models import Order
from apps.orders.selectors import order_list_queryset


class Command(BaseCommand):
    help = "So sánh số truy vấn khi duyệt tối đa 20 đơn hàng."

    def handle(self, *args, **options):
        def measure(queryset):
            count = 0

            def count_queries(execute, sql, params, many, context):
                nonlocal count
                count += 1
                return execute(sql, params, many, context)

            with connection.execute_wrapper(count_queries):
                for order in queryset[:20]:
                    _ = order.user.username
                    for item in order.items.all():
                        _ = item.product.name
            return count

        before = measure(Order.objects.order_by("-created_at", "-pk"))
        after = measure(order_list_queryset())
        self.stdout.write(f"Trước: {before} truy vấn. Sau: {after} truy vấn.")
        self.stdout.write("Kế hoạch truy vấn theo trạng thái mới:")
        self.stdout.write(Order.objects.filter(status=Order.Status.NEW).order_by("created_at").explain())
