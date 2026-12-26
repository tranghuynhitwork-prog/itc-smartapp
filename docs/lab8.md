# Bài 3, Lab 8 — QuerySet và đặt hàng

## Truy vấn trong Django shell

```python
from apps.catalog.models import Product
from apps.orders.models import Order

products = Product.objects.active().in_stock().with_category().cheaper_than(200000)
for product in products:
    print(product.name, product.category.name, product.is_available())

for order in Order.objects.with_total():
    print(order.pk, order.total_amount)
```

`with_total()` tính tổng trong cơ sở dữ liệu. `order.total` tính từ các dòng đơn đã tải hoặc truy vấn các dòng khi chưa tải.

## Đặt hàng

```python
from django.contrib.auth import get_user_model
from apps.orders.services import place_order

user = get_user_model().objects.get(username="student")
# Thay ID bằng ID sản phẩm đang bán và còn đủ hàng.
order = place_order(user, {1: 2})
print(order.pk, order.total)
```

Service kiểm tra số lượng, khóa sản phẩm theo thứ tự ID, lưu đơn giá lúc mua và trừ tồn kho trong một transaction. Khi có lỗi, đơn và các thay đổi tồn kho được rollback. PostgreSQL hỗ trợ khóa dòng qua `select_for_update()`.

Ba test cho đặt thành công, thiếu hàng và rollback nằm trong `apps/orders/tests.py`.
