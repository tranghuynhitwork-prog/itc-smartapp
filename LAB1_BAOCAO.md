# BÁO CÁO LAB 1: XÂY DỰNG NỀN TẢNG DỰ ÁN ITC SMARTAPP

## 1. Ảnh chụp màn hình kiểm tra

- **Trang chủ (`/`):**

  ![Trang chủ ITC SmartApp](docs/screenshots/01_trang_chu.png)

- **Danh sách sản phẩm (`/products/`):**

  ![Danh sách sản phẩm ITC SmartApp](docs/screenshots/02_danh_sach_san_pham.png)

- **Trang Dashboard (`/dashboard/`):**

  ![Trang Dashboard ITC SmartApp](docs/screenshots/03_dashboard.png)

- **Trang Admin danh sách sản phẩm (`/admin/catalog/product/`):**

  ![Trang Admin danh sách sản phẩm](docs/screenshots/04_admin_san_pham.png)

- **Trang Đơn hàng (`/orders/`):**
  `[Chèn ảnh chụp màn hình Trang Đơn hàng]`
- **Trang Thông báo (`/notices/`):**
  `[Chèn ảnh chụp màn hình Trang Thông báo]`
- **Trang Đăng nhập (`/accounts/login/`):**
  `[Chèn ảnh chụp màn hình Trang Đăng nhập]`
- **Kết quả `python manage.py showmigrations`:**
  `[Chèn ảnh chụp màn hình showmigrations]`

---

## 2. Đo và tối ưu truy vấn N+1 (Phần D2)

Đo trực tiếp trên cơ sở dữ liệu PostgreSQL hiện tại (`3` đơn hàng, `10` sản phẩm, `1` người dùng) bằng `CaptureQueriesContext`:

| Trường hợp | Số truy vấn thực tế | Công thức tổng quát (với `N` đơn) | Ghi chú |
| --- | --- | --- | --- |
| Chưa tối ưu (`Order.objects.all()[:10]`) | **7 truy vấn** | `1 + 2N` truy vấn | `1` truy vấn lấy 3 đơn + `3` truy vấn lấy `o.user` + `3` truy vấn lấy `o.items.all()` |
| Đã tối ưu (`Order.objects.with_items()[:10]`) | **3 truy vấn** | **Cố định 3 truy vấn** | `1` truy vấn `JOIN accounts_user` (`select_related("user")`) + `1` truy vấn `items` + `1` truy vấn `product` (`prefetch_related("items__product")`) |

**Giải thích:**
- Truy vấn lấy `user` biến mất nhờ `select_related("user")` (dùng `INNER JOIN` ngay trong câu SQL đầu tiên).
- Truy vấn lấy `items` và `product` được gom thành 2 câu `SELECT ... WHERE ... IN (...)` nhờ `prefetch_related("items__product")`.
- Trong `Order.total`, thuộc tính gọi `self.items.all()`. Vì `items` đã được cache sẵn bởi `prefetch_related`, Django đọc trực tiếp từ bộ nhớ đệm thay vì phát sinh truy vấn mới cho mỗi đơn hàng.

---

## 3. Kết quả 6 bài tập truy vấn ORM (Phần D3)

Thực hiện trực tiếp trên PostgreSQL qua `python manage.py shell`:

1. **Số đơn theo từng trạng thái:**
   ```python
   list(Order.objects.values("status").annotate(n=Count("id")).order_by("status"))
   ```
   Kết quả:
   ```python
   [{'status': 'completed', 'n': 1}, {'status': 'new', 'n': 1}, {'status': 'paid', 'n': 1}]
   ```

2. **5 sản phẩm bán chạy nhất:**
   ```python
   [(p.name, p.sold) for p in Product.objects.with_sales().order_by("-sold", "pk")[:5]]
   ```
   Kết quả:
   ```python
   [('Áo thun', 6), ('Áo sơ mi', 6), ('Áo khoác', 6), ('Quần jean', 0), ('Chuột không dây', 0)]
   ```

3. **Sản phẩm chưa từng được bán:**
   ```python
   list(Product.objects.with_sales().filter(sold=0).values_list("name", flat=True))
   ```
   Kết quả:
   ```python
   ['Hộp bút', 'Bàn phím', 'Tai nghe', 'Bút bi', 'Quần jean', 'Chuột không dây', 'Sổ tay']
   ```

4. **Tổng chi tiêu của từng người dùng:**
   ```python
   money = DecimalField(max_digits=24, decimal_places=0)
   [(u.username, int(u.spent)) for u in User.objects.annotate(
       spent=Coalesce(Sum(F("orders__items__quantity") * F("orders__items__unit_price"), output_field=money), Decimal("0"))
   ).order_by("-spent", "pk")]
   ```
   Kết quả:
   ```python
   [('admin', 4182000)]
   ```

5. **Doanh thu từng đơn, sắp xếp giảm dần:**
   ```python
   [(o.pk, int(o.total_amount)) for o in Order.objects.with_total().order_by("-total_amount", "pk")]
   ```
   Kết quả:
   ```python
   [(1, 1394000), (2, 1394000), (3, 1394000)]
   ```

6. **Danh sách sản phẩm đang bán kèm danh mục và thẻ (đo số truy vấn):**
   ```python
   with CaptureQueriesContext(connection) as ctx6:
       items = list(Product.objects.active().in_stock().listing())
       for p in items:
           _ = (p.category.name, [t.name for t in p.tags.all()])
   ```
   Kết quả: `10` sản phẩm, chỉ tốn **2 truy vấn** (`1` truy vấn `JOIN catalog_category`, `1` truy vấn `prefetch_related("tags")`).

---

## 4. Trả lời các câu hỏi củng cố

1. **Vì sao `unit_price` được lưu trong `OrderItem` thay vì lấy giá từ `Product`?**
   Giá sản phẩm có thể thay đổi theo thời gian (khuyến mãi, điều chỉnh giá). Lưu `unit_price` tại thời điểm đặt hàng giúp bảo toàn lịch sử giá và doanh thu chính xác của các đơn hàng cũ.
2. **Vì sao dùng `on_delete=models.PROTECT` cho `Product` và `User` trong đơn hàng?**
   Tránh việc vô tình xóa sản phẩm hoặc tài khoản người dùng làm mất dữ liệu lịch sử đơn hàng và báo cáo doanh thu.
3. **Vì sao cần cấu hình `AUTH_USER_MODEL = "accounts.User"` ngay từ đầu dự án?**
   Django tạo khóa ngoại trỏ tới model User ngay trong các migration đầu tiên (`admin`, `auth`, `orders`, ...). Đổi sau khi đã migrate dễ gây xung đột `InconsistentMigrationHistory`.
4. **Tính idempotent của lệnh `seed_shop` hoạt động như thế nào?**
   Dùng `SeedShopRun` / `get_or_create` theo khóa duy nhất để kiểm tra đợt dữ liệu đã tồn tại, giúp chạy lại nhiều lần không nhân đôi bản ghi.
5. **Phân biệt `select_related` và `prefetch_related`:**
   `select_related` dùng `SQL JOIN` cho quan hệ đơn (`ForeignKey`, `OneToOneField`); `prefetch_related` chạy truy vấn riêng với `WHERE id IN (...)` rồi ghép trong Python cho quan hệ nhiều (`ManyToManyField`, reverse `ForeignKey`).

---

## 5. Các lỗi hệ thống và giao diện đã khắc phục

- **Hệ thống & Cơ sở dữ liệu:**
  - Cấu hình `AUTH_USER_MODEL = 'accounts.User'`, `LANGUAGE_CODE = 'vi'`, `TIME_ZONE = 'Asia/Ho_Chi_Minh'` và tạo lại `accounts/migrations/0001_initial.py` để tránh `InconsistentMigrationHistory`.
  - Cổng `5432` bị container khác (`sporthub-postgres`) chiếm trên máy, khắc phục bằng cách chạy container `itc-pg` trên cổng `5434` và cập nhật `DATABASE_URL` trong `.env`.
- **Giao diện (UI/CSS):**
  - Tách bạch `static/css/site.css` và `apps/dashboard/static/dashboard/dashboard.css` khỏi các class lõi Bootstrap 5 (`.container`, `.card`, `.btn`, `.btn-secondary`), dùng biến token thống nhất.
  - Nới layout dashboard/sản phẩm/đơn hàng sang `container-xl`, giữ `.site-container-narrow` (`960px`) cho trang đọc (Thông báo, Đăng nhập).
  - Bổ sung `django.contrib.messages` vào `templates/base.html`, chuẩn hóa form đăng nhập/lọc sản phẩm với `form-control` và `invalid-feedback`, đồng bộ `.empty-state`, phân trang Bootstrap, badge trạng thái đơn hàng và giới hạn chiều cao ảnh bìa thông báo.
