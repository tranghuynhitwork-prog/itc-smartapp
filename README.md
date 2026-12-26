# ITC SmartApp

Cổng thông tin và thương mại nhỏ của khoa Công nghệ Thông tin, xây dựng bằng **Django**, **PostgreSQL** và **Bootstrap 5**.

- **Liên kết mã nguồn (GitHub):** [https://github.com/tranghuynhitwork-prog/itc-smartapp](https://github.com/tranghuynhitwork-prog/itc-smartapp)

## Cài đặt và chạy dự án (Local)

1. **Tạo và kích hoạt môi trường ảo (PowerShell):**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

2. **Tạo tệp biến môi trường `.env`:**

   Sao chép `.env.example` thành `.env` và điền `SECRET_KEY`, `DATABASE_URL` phù hợp với PostgreSQL của bạn (ví dụ khi chạy Docker trên cổng `5434`: `postgres://itc_user:itc_password@localhost:5434/itc_smartapp`).

3. **Khởi tạo PostgreSQL bằng Docker (tùy chọn):**

   ```powershell
   docker run -d --name itc-pg -e POSTGRES_DB=itc_smartapp -e POSTGRES_USER=itc_user -e POSTGRES_PASSWORD=itc_password -p 5434:5432 postgres:16
   ```

4. **Chạy migration, nạp dữ liệu mẫu và khởi chạy server:**

   ```powershell
   python manage.py migrate
   python manage.py seed_catalog
   python manage.py createsuperuser
   python manage.py runserver
   ```

   Mở trình duyệt tại `http://127.0.0.1:8000/`.

## Danh sách các app và chức năng

| App | Trách nhiệm | Chức năng chính |
| --- | --- | --- |
| `apps.core` | Dùng chung toàn dự án | `TimeStampedModel` (abstract), `PageTitleMixin`, `site_info` context processor |
| `apps.accounts` | Người dùng & xác thực | Custom `User` (`AUTH_USER_MODEL = "accounts.User"`), `Profile` (`OneToOneField`), đăng nhập/đăng xuất |
| `apps.catalog` | Danh mục & sản phẩm | `Category`, `Tag`, `Product`, `ProductTag`, `Review`, `ProductQuerySet`, lọc/tìm kiếm, danh sách & chi tiết sản phẩm |
| `apps.orders` | Đơn hàng & thống kê | `Order`, `OrderItem`, `OrderQuerySet`, dịch vụ `place_order`, `seed_shop`, `reports` |
| `apps.dashboard` | Trang chủ & điều khiển | Trang chủ, dashboard doanh thu, đơn theo trạng thái, top 5 sản phẩm bán chạy, 5 đơn gần nhất |
| `apps.notices` | Thông báo khoa | `Notice`, danh sách & chi tiết thông báo có ảnh bìa |

## Kiểm thử và cấu hình môi trường

- `config.settings.dev` được dùng mặc định khi chạy `manage.py`.
- `config.settings.prod` bật các thiết lập bảo mật, SMTP và WhiteNoise.
- `config.settings.test` dùng SQLite in-memory để chạy test nhanh:

  ```powershell
  python manage.py test --settings=config.settings.test
  ```

- Không đưa `.env`, `media/`, `staticfiles/` và `venv/` vào Git.
- Tài liệu bổ sung: [ERD](docs/erd.md), [dữ liệu mẫu](docs/lab9b.md), [kết quả đo truy vấn](docs/perf.md) và [Báo cáo Lab 1](LAB1_BAOCAO.md).
