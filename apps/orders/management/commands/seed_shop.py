import random
from time import perf_counter

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction
from django.db.models import Q

from apps.accounts.models import Profile
from apps.catalog.models import Category, Product, ProductTag, Review, Tag
from apps.orders.models import Order, OrderItem, SeedShopRun


class Command(BaseCommand):
    help = "Tạo dữ liệu cửa hàng mẫu có thể chạy lại trong môi trường dev."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Xóa đợt seed trước và tạo lại.")

    def handle(self, *args, **options):
        started = perf_counter()
        if not settings.DEBUG and settings.SETTINGS_MODULE != "config.settings.test":
            raise CommandError("Chỉ chạy seed_shop trong môi trường dev hoặc test.")
        try:
            from faker import Faker
        except ImportError as exc:
            raise CommandError("Cài thư viện bằng pip install -r requirements/dev.txt.") from exc

        try:
            with transaction.atomic():
                run, created = SeedShopRun.objects.get_or_create(key="lab7")
                run = SeedShopRun.objects.select_for_update().get(pk=run.pk)
                if not created:
                    if options["clear"]:
                        self.clear_run(run.records)
                    elif run.records.get("version") == 9:
                        self.stdout.write("Đã có dữ liệu seed. Dùng --clear để tạo lại.")
                        return
                records = self.create_data(Faker) if created or options["clear"] else run.records
                records = self.expand_data(records, Faker)
                run.records = records
                run.save(update_fields=["records"])
        except IntegrityError as exc:
            raise CommandError("Dữ liệu mẫu trùng khóa hoặc còn liên kết cần giữ lại.") from exc
        self.stdout.write(self.style.SUCCESS(
            f"Đợt seed có {len(records['categories'])} danh mục, {len(records['tags'])} thẻ, "
            f"{len(records['products'])} sản phẩm, {len(records['users'])} user, "
            f"{len(records['orders'])} đơn và {len(records['reviews'])} đánh giá. "
            f"Thời gian {perf_counter() - started:.2f} giây."
        ))

    def clear_run(self, records):
        categories = records["categories"]
        tags = records["tags"]
        products = records["products"]
        users = records["users"]
        orders = records["orders"]
        items = records["items"]
        links = records["links"]
        reviews = records.get("reviews", [])
        external = (
            Product.objects.filter(category_id__in=categories).exclude(pk__in=products).exists()
            or Order.objects.filter(user_id__in=users).exclude(pk__in=orders).exists()
            or OrderItem.objects.filter(Q(order_id__in=orders) | Q(product_id__in=products))
            .exclude(pk__in=items).exists()
            or ProductTag.objects.filter(Q(product_id__in=products) | Q(tag_id__in=tags))
            .exclude(pk__in=links).exists()
            or Review.objects.filter(Q(product_id__in=products) | Q(user_id__in=users))
            .exclude(pk__in=reviews).exists()
        )
        if external:
            raise CommandError("Có dữ liệu khác liên kết với đợt seed. Đã hủy xóa.")
        Review.objects.filter(pk__in=reviews).delete()
        OrderItem.objects.filter(pk__in=items).delete()
        Order.objects.filter(pk__in=orders).delete()
        ProductTag.objects.filter(pk__in=links).delete()
        Product.objects.filter(pk__in=products).delete()
        Tag.objects.filter(pk__in=tags).delete()
        Category.objects.filter(pk__in=categories).delete()
        get_user_model().objects.filter(pk__in=users).delete()

    def create_data(self, faker_class):
        fake = faker_class("vi_VN")
        fake.seed_instance(42)
        rng = random.Random(42)
        category_names = ["Thời trang", "Điện tử", "Văn phòng phẩm", "Gia dụng", "Sách"]
        categories = Category.objects.bulk_create([
            Category(name=name, slug=f"seed-shop-cat-{i}")
            for i, name in enumerate(category_names, 1)
        ])
        tags = Tag.objects.bulk_create([
            Tag(name=f"Seed shop thẻ {i}", slug=f"seed-shop-tag-{i}") for i in range(1, 11)
        ])
        products = Product.objects.bulk_create([
            Product(
                category=rng.choice(categories), name=fake.sentence(nb_words=3).rstrip("."),
                slug=f"seed-shop-product-{i}", price=rng.randint(10, 500) * 1000,
                stock=rng.randint(0, 100),
            ) for i in range(1, 201)
        ], batch_size=200)
        links = ProductTag.objects.bulk_create([
            ProductTag(product=product, tag=tag)
            for product in products for tag in rng.sample(tags, rng.randint(1, 3))
        ], batch_size=200)
        user_model = get_user_model()
        users = user_model.objects.bulk_create([
            user_model(
                username=f"seed_shop_{i:03d}", first_name=fake.first_name(),
                last_name=fake.last_name(), password=make_password(None),
            ) for i in range(1, 21)
        ])
        Profile.objects.bulk_create([Profile(user=user, address=fake.address()) for user in users])
        orders = Order.objects.bulk_create([
            Order(user=users[i % len(users)], status=rng.choice(Order.Status.values))
            for i in range(100)
        ])
        items = OrderItem.objects.bulk_create([
            OrderItem(order=order, product=product, quantity=rng.randint(1, 4), unit_price=product.price)
            for order in orders for product in rng.sample(products, rng.randint(1, 4))
        ], batch_size=200)
        return {
            "categories": [obj.pk for obj in categories], "tags": [obj.pk for obj in tags],
            "products": [obj.pk for obj in products], "users": [obj.pk for obj in users],
            "orders": [obj.pk for obj in orders], "items": [obj.pk for obj in items],
            "links": [obj.pk for obj in links],
        }

    def expand_data(self, records, faker_class):
        models = {
            "categories": Category, "tags": Tag, "products": Product,
            "users": get_user_model(), "orders": Order, "items": OrderItem, "links": ProductTag,
        }
        for key, model in models.items():
            if model.objects.filter(pk__in=records[key]).count() != len(records[key]):
                raise CommandError("Đợt seed cũ thiếu dữ liệu. Kiểm tra dữ liệu trước khi dùng --clear.")

        fake = faker_class("vi_VN")
        fake.seed_instance(9009)
        rng = random.Random(9009)

        def load(key):
            objects = models[key].objects.in_bulk(records[key])
            return [objects[pk] for pk in records[key]]

        categories = load("categories")
        tags = load("tags")
        products = load("products")
        users = load("users")
        new_categories = Category.objects.bulk_create([
            Category(name=name, slug=f"seed-shop-cat-{i}")
            for i, name in enumerate(["Sức khỏe", "Thể thao", "Đồ chơi", "Du lịch", "Phụ kiện"], 6)
        ])
        categories.extend(new_categories)
        new_products = Product.objects.bulk_create([
            Product(
                category=rng.choice(categories), name=fake.sentence(nb_words=3).rstrip("."),
                slug=f"seed-shop-product-{i}", price=rng.randint(10, 500) * 1000,
                stock=rng.randint(0, 100),
            ) for i in range(201, 501)
        ], batch_size=200)
        products.extend(new_products)
        links = ProductTag.objects.bulk_create([
            ProductTag(product=product, tag=tag)
            for product in new_products for tag in rng.sample(tags, rng.randint(1, 3))
        ], batch_size=200)
        user_model = get_user_model()
        new_users = user_model.objects.bulk_create([
            user_model(
                username=f"seed_shop_{i:03d}", first_name=fake.first_name(),
                last_name=fake.last_name(), password=make_password(None),
            ) for i in range(21, 31)
        ])
        Profile.objects.bulk_create([Profile(user=user, address=fake.address()) for user in new_users])
        users.extend(new_users)
        orders = Order.objects.bulk_create([
            Order(user=rng.choice(users), status=rng.choice(Order.Status.values)) for _ in range(200)
        ])
        items = OrderItem.objects.bulk_create([
            OrderItem(order=order, product=product, quantity=rng.randint(1, 4), unit_price=product.price)
            for order in orders for product in rng.sample(products, rng.randint(1, 4))
        ], batch_size=200)
        pairs = rng.sample(range(len(users) * len(products)), 600)
        reviews = Review.objects.bulk_create([
            Review(
                user=users[pair // len(products)], product=products[pair % len(products)],
                rating=rng.randint(1, 5), comment=fake.sentence(),
            ) for pair in pairs
        ], batch_size=200)
        for key, objects in {
            "categories": new_categories, "products": new_products, "users": new_users,
            "orders": orders, "items": items, "links": links,
        }.items():
            records[key].extend(obj.pk for obj in objects)
        records["reviews"] = [obj.pk for obj in reviews]
        records["version"] = 9
        return records
