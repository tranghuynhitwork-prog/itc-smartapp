# Bài 3, Lab 7 — Migration và dữ liệu mẫu

## Nạp dữ liệu

```powershell
python -m pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_shop
python manage.py seed_shop
```

Lab 7 dùng 5 danh mục, 10 thẻ, 200 sản phẩm, 20 tài khoản có hồ sơ và 100 đơn. Từ Lab 9B, lệnh mở rộng đợt seed lên 500 sản phẩm và 600 đánh giá. Lần chạy tiếp theo giữ nguyên dữ liệu. Các tài khoản mẫu không có mật khẩu đăng nhập.

Để tạo lại đợt mẫu, chạy `python manage.py seed_shop --clear`. Lệnh lưu ID của từng bản ghi do nó tạo trong `SeedShopRun` và dùng transaction khi xóa, tạo dữ liệu. Nếu phát hiện liên kết từ đơn hàng, sản phẩm hoặc thẻ bên ngoài đợt seed, lệnh sẽ hủy thao tác xóa.

Lệnh chỉ hoạt động trong settings dev có `DEBUG=True` hoặc settings test. Faker và bộ sinh số ngẫu nhiên dùng seed cố định để tái lập dữ liệu mẫu.

## Migration dữ liệu

`catalog/migrations/0003_fill_missing_product_slugs.py` điền slug cho sản phẩm có slug rỗng. Migration giữ slug đã có và thêm hậu tố khi trùng tên. Thao tác quay lui giữ các slug đã điền.

## Kết quả thực hành

Lab 7 ban đầu tạo 238 dòng đơn trên SQLite tạm. Kết quả hiện tại xem tại [lab9b.md](lab9b.md).
