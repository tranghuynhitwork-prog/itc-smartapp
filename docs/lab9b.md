# Bài 3, Lab 9B — Dữ liệu mẫu cửa hàng

```powershell
python -m pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_shop
python manage.py seed_shop --clear
```

Lệnh mở rộng đợt Lab 7 hiện có lên 10 danh mục, 10 thẻ, 500 sản phẩm, 30 user có hồ sơ, 300 đơn và 600 đánh giá. Mỗi sản phẩm có 1–3 thẻ. Chạy lại không tạo bản ghi trùng.

`--clear` xóa và tạo lại các bản ghi thuộc đợt seed đã lưu. Lệnh hủy thao tác nếu phát hiện dữ liệu khác liên kết với đợt mẫu.

## Kết quả trên SQLite tạm

Lần tạo đầu mất 0,76 giây. Sau khi chạy lại và dùng `--clear`, số lượng vẫn đúng. Số thẻ trên mỗi sản phẩm nằm trong khoảng 1–3.

Thời gian trên PostgreSQL phụ thuộc máy và cấu hình kết nối.
