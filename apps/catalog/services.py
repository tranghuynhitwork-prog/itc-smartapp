from django.db.models import F, Q
from django.utils import timezone

from .models import Product


def search_products(keyword=None, category=None, min_price=None, max_price=None):
    filters = Q(is_active=True)
    if keyword:
        filters &= Q(name__icontains=keyword.strip())
    if category:
        filters &= Q(category=category) if not isinstance(category, str) else Q(category__slug=category)
    if min_price is not None:
        filters &= Q(price__gte=min_price)
    if max_price is not None:
        filters &= Q(price__lte=max_price)
    return Product.objects.filter(filters).listing().order_by("name", "pk")


def decrease_stock(product_id, qty):
    """Trừ tồn kho nếu sản phẩm tồn tại và còn đủ hàng."""
    if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
        raise ValueError("Số lượng phải là số nguyên dương.")
    updated = Product.objects.filter(pk=product_id, stock__gte=qty).update(
        stock=F("stock") - qty, updated_at=timezone.now()
    )
    return updated == 1
