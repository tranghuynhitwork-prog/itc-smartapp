from django.db import transaction

from apps.catalog.models import Product
from apps.catalog.services import decrease_stock
from .models import Order, OrderItem


@transaction.atomic
def place_order(user, cart):
    """Tạo đơn từ mapping ID sản phẩm sang số lượng."""
    if not cart:
        raise ValueError("Giỏ hàng trống.")
    for product_id, qty in cart.items():
        if isinstance(product_id, bool) or not isinstance(product_id, int) or product_id <= 0:
            raise ValueError("ID sản phẩm phải là số nguyên dương.")
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise ValueError("Số lượng phải là số nguyên dương.")

    # Khóa theo thứ tự ID để các đơn đồng thời lấy khóa cùng thứ tự.
    products = {
        product.pk: product for product in
        Product.objects.select_for_update().filter(pk__in=cart).order_by("pk")
    }
    if len(products) != len(cart):
        raise ValueError("Có sản phẩm không tồn tại.")
    for product_id, qty in cart.items():
        product = products[product_id]
        if not product.is_active or product.stock < qty:
            raise ValueError(f"Sản phẩm {product.name} không đủ hàng hoặc đã ngừng bán.")

    order = Order.objects.create(user=user)
    for product_id in sorted(cart):
        product = products[product_id]
        qty = cart[product_id]
        if not decrease_stock(product_id, qty):
            raise ValueError(f"Sản phẩm {product.name} không đủ hàng.")
        OrderItem.objects.create(order=order, product=product, quantity=qty, unit_price=product.price)
    return order
