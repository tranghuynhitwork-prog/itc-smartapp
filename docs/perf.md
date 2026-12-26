# Đo hiệu suất truy vấn đơn hàng

## Kết quả Lab 6

Đo trên SQLite tạm với 5 đơn, mỗi đơn có 3 dòng hàng. Lệnh duyệt người dùng và sản phẩm của từng dòng đơn.

| Cách tải dữ liệu | Số truy vấn |
|---|---:|
| Truy cập từng quan hệ | 26 |
| `select_related("user")` và `prefetch_related` dòng hàng có `select_related("product")` | 2 |

Trang `/orders/` thêm một truy vấn đếm cho phân trang. Với trang có đơn hàng, phần lấy dữ liệu đơn và dòng hàng dùng 3 truy vấn, chưa tính truy vấn xác thực phiên đăng nhập.

Kế hoạch SQLite khi lọc trạng thái `new` sử dụng `orders_status_created_idx`. Chỉ mục gồm `status` và `created_at` đã được khai báo trong model `Order`. Kế hoạch trên PostgreSQL có thể khác tùy dữ liệu và thống kê.

## Chạy lại trên máy

```powershell
python -m pip install -r requirements/dev.txt
python manage.py migrate
python manage.py profile_orders
python manage.py runserver
```

`profile_orders` so sánh tối đa 20 đơn và in kế hoạch truy vấn của cơ sở dữ liệu đang dùng. Cần có dữ liệu đơn hàng để quan sát mức giảm truy vấn. Debug Toolbar có trong settings dev khi thư viện được cài.

Người dùng thường chỉ xem đơn của mình. Nhân viên có thể xem tất cả đơn.

## Kết quả Lab 9C

Đo trên SQLite tạm với dữ liệu `seed_shop` gồm 500 sản phẩm, 300 đơn và 600 đánh giá. Thời gian là một lần chạy trên môi trường này.

| Báo cáo | Số dòng | Truy vấn | Thời gian |
|---|---:|---:|---:|
| Số sản phẩm theo danh mục | 10 | 1 | 1,07 ms |
| Doanh thu theo danh mục | 10 | 1 | 1,66 ms |
| Top sản phẩm bán chạy | 10 | 1 | 1,30 ms |
| Điểm trung bình sản phẩm | 353 | 1 | 8,42 ms |
| Top khách và đơn gần nhất | 5 | 1 | 3,89 ms |
| Doanh thu theo tháng | 1 | 1 | 22,22 ms |

Khi duyệt 20 đơn đầu, `profile_orders` ghi nhận 94 truy vấn trước tối ưu và 2 truy vấn sau tối ưu. Kế hoạch SQLite sử dụng `orders_status_created_idx` khi lọc trạng thái.

Các báo cáo doanh thu và đơn gần nhất chỉ tính đơn `completed`. Xem các hàm tại [reports.py](../apps/orders/reports.py). Số dòng và thời gian có thể thay đổi theo dữ liệu, múi giờ và cơ sở dữ liệu.
