from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Category, Product


class Command(BaseCommand):
    help = "Thêm 3 danh mục và 10 sản phẩm mẫu cho Lab 2."

    @transaction.atomic
    def handle(self, *args, **options):
        data = [
            ("Thời trang", "thoi-trang", [
                ("Áo thun", "ao-thun", 99000, 30),
                ("Áo sơ mi", "ao-so-mi", 199000, 20),
                ("Quần jean", "quan-jean", 299000, 15),
                ("Áo khoác", "ao-khoac", 399000, 10),
            ]),
            ("Điện tử", "dien-tu", [
                ("Chuột không dây", "chuot-khong-day", 159000, 25),
                ("Bàn phím", "ban-phim", 349000, 18),
                ("Tai nghe", "tai-nghe", 249000, 22),
            ]),
            ("Văn phòng phẩm", "van-phong-pham", [
                ("Sổ tay", "so-tay", 45000, 40),
                ("Bút bi", "but-bi", 10000, 100),
                ("Hộp bút", "hop-but", 59000, 35),
            ]),
        ]
        categories_created = products_created = 0
        for name, slug, products in data:
            category, created = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            categories_created += int(created)
            for product_name, product_slug, price, stock in products:
                _, created = Product.objects.get_or_create(
                    slug=product_slug,
                    defaults={"category": category, "name": product_name, "price": price, "stock": stock},
                )
                products_created += int(created)
        self.stdout.write(self.style.SUCCESS(
            f"Đã thêm {categories_created} danh mục và {products_created} sản phẩm."
        ))
