# ERD cửa hàng ITC SmartApp

Thiết kế cho Bài 3. Các model nghiệp vụ kế thừa `TimeStampedModel` để có `created_at` và `updated_at`.

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o{ ORDER : places
    USER ||--o{ REVIEW : writes
    CATEGORY ||--o{ PRODUCT : contains
    PRODUCT ||--o{ PRODUCT_TAG : has
    TAG ||--o{ PRODUCT_TAG : labels
    ORDER ||--o{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : appears_in
    PRODUCT ||--o{ REVIEW : receives

    USER {
        int id PK
        string username
    }
    PROFILE {
        int id PK
        int user_id FK, UK
    }
    CATEGORY {
        int id PK
        string name
        string slug UK
    }
    PRODUCT {
        int id PK
        int category_id FK
        string name
        string slug UK
        decimal price
        int stock
        boolean is_active
    }
    TAG {
        int id PK
        string name
        string slug UK
    }
    PRODUCT_TAG {
        int id PK
        int product_id FK
        int tag_id FK
    }
    ORDER {
        int id PK
        int user_id FK
        string status
    }
    ORDER_ITEM {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
    }
    REVIEW {
        int id PK
        int product_id FK
        int user_id FK
        int rating
        string comment
    }
```

## Quan hệ và ràng buộc

- `User` và `Profile` có quan hệ 1–1 qua `OneToOneField`. Tạo profile khi tạo user.
- `Category` và `Product` có quan hệ 1–N. Dùng `PROTECT` để chặn xóa danh mục còn sản phẩm.
- `Product` và `Tag` có quan hệ N–N qua `ProductTag`. Mỗi cặp sản phẩm và thẻ là duy nhất.
- `User` có nhiều `Order`. `Order` và `Product` có quan hệ N–N qua `OrderItem`, lưu số lượng và đơn giá tại thời điểm mua. Dùng `PROTECT` với sản phẩm đã có trong đơn.
- `Review` liên kết với một user và một sản phẩm. Điểm đánh giá nằm trong khoảng 1–5. Mỗi user chỉ có một đánh giá cho mỗi sản phẩm. Sản phẩm có đánh giá được bảo vệ bằng `PROTECT`.
- Giá và tồn kho không âm, số lượng mỗi dòng đơn lớn hơn 0. Dùng `DecimalField` cho giá và ràng buộc trong cơ sở dữ liệu.
- Tạo chỉ mục cho `Order(status, created_at)` và `Product(category, price)`.

`User` dùng model người dùng hiện có của Django. `ProductTag` và `User` là hai bảng bổ sung bên cạnh bảy model nghiệp vụ `Profile`, `Category`, `Product`, `Tag`, `Order`, `OrderItem`, `Review`.

## Câu hỏi nghiệp vụ

1. Mỗi danh mục có bao nhiêu sản phẩm đang bán?
2. Mười sản phẩm nào có tổng số lượng bán cao nhất trong các đơn đã hoàn tất?
3. Doanh thu các đơn đã hoàn tất theo từng tháng là bao nhiêu?
4. Năm khách hàng nào chi tiêu nhiều nhất trong các đơn đã hoàn tất?
5. Mỗi sản phẩm có điểm đánh giá trung bình bao nhiêu?
