# Bài 3, Lab 4 — Truy vấn sản phẩm

Trang `/products/` lọc sản phẩm đang bán theo từ khóa, danh mục và khoảng giá. Mỗi trang có tối đa 8 sản phẩm.

## Năm truy vấn trong Django shell

Chạy `python manage.py shell` sau khi migrate và nạp dữ liệu mẫu bằng `python manage.py seed_catalog`.

```python
from apps.catalog.services import search_products

queries = [
    search_products(),
    search_products(keyword="áo"),
    search_products(category="thoi-trang"),
    search_products(min_price=100000, max_price=300000),
    search_products(keyword="áo", category="thoi-trang", max_price=200000),
]
for query in queries:
    print(query.query)
```

## Trừ tồn kho

`decrease_stock(product_id, qty)` trả về `True` khi cập nhật thành công và `False` khi không tìm thấy sản phẩm hoặc không đủ hàng. Số lượng phải là số nguyên dương.

```python
from apps.catalog.services import decrease_stock

# Thay 1 bằng ID sản phẩm cần trừ tồn kho.
decrease_stock(1, 2)
```

Hàm kiểm tra tồn kho trong điều kiện `UPDATE` và dùng `F()` để trừ ngay trong cơ sở dữ liệu.
