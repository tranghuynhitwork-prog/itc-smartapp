# Bài 3, Lab 5 — Báo cáo bán hàng

Các hàm nằm trong `apps/orders/reports.py`. Báo cáo doanh thu chỉ tính đơn có trạng thái `completed`. Doanh thu dòng hàng bằng số lượng nhân với đơn giá đã lưu khi đặt hàng. Tháng được xác định theo múi giờ Django đang sử dụng và thời điểm tạo đơn.

## Chạy trong Django shell

```python
from apps.orders import reports

for category in reports.category_product_counts():
    print(category.name, category.product_count)
for row in reports.revenue_by_category():
    print(row)
for user in reports.top_customers():
    print(user.pk, user.spent)
for product in reports.products_by_stock_level():
    print(product.name, product.stock_level)
for row in reports.monthly_revenue():
    print(row)
```

Mỗi QuerySet chạy một truy vấn khi được duyệt. Báo cáo theo danh mục và tháng chỉ trả các nhóm có dòng hàng trong đơn hoàn tất. Danh mục không có sản phẩm vẫn xuất hiện trong báo cáo đếm.

## SQL tương đương về ý nghĩa

Các câu dưới đây rút gọn cột hiển thị. Django có thể dùng cú pháp khác tùy cơ sở dữ liệu.

```sql
-- category_product_counts
SELECT c.id, c.name, COUNT(p.id) AS product_count
FROM catalog_category c LEFT JOIN catalog_product p ON p.category_id = c.id
GROUP BY c.id, c.name;

-- revenue_by_category
SELECT c.id, c.name, SUM(i.quantity * i.unit_price) AS revenue
FROM orders_orderitem i
JOIN orders_order o ON o.id = i.order_id
JOIN catalog_product p ON p.id = i.product_id
JOIN catalog_category c ON c.id = p.category_id
WHERE o.status = 'completed'
GROUP BY c.id, c.name ORDER BY revenue DESC;

-- top_customers, dùng tên bảng User mặc định
SELECT u.id, SUM(i.quantity * i.unit_price) AS spent
FROM auth_user u JOIN orders_order o ON o.user_id = u.id
JOIN orders_orderitem i ON i.order_id = o.id
WHERE o.status = 'completed'
GROUP BY u.id HAVING SUM(i.quantity * i.unit_price) > 0
ORDER BY spent DESC LIMIT 5;

-- products_by_stock_level
SELECT name, CASE WHEN stock = 0 THEN 'out'
  WHEN stock < 5 THEN 'low' ELSE 'available' END AS stock_level
FROM catalog_product;

-- monthly_revenue, PostgreSQL
SELECT DATE_TRUNC('month', o.created_at) AS month,
  SUM(i.quantity * i.unit_price) AS revenue
FROM orders_orderitem i JOIN orders_order o ON o.id = i.order_id
WHERE o.status = 'completed'
GROUP BY month ORDER BY month;
```
