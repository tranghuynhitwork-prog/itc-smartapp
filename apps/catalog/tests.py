from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.catalog.models import Category, Product, ProductTag, Tag
from apps.orders.models import Order, OrderItem


class ProductQuerySetAndOrderTotalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="tester")
        cls.category = Category.objects.create(name="Lab1 Test Cat", slug="lab1-test-cat")
        cls.tag = Tag.objects.create(name="Mới", slug="moi")

        cls.p_active_in_stock = Product.objects.create(
            category=cls.category,
            name="Laptop Pro",
            slug="laptop-pro",
            price=Decimal("15000000"),
            stock=10,
            is_active=True,
        )
        ProductTag.objects.create(product=cls.p_active_in_stock, tag=cls.tag)

        cls.p_active_out_of_stock = Product.objects.create(
            category=cls.category,
            name="Chuột hết hàng",
            slug="chuot-het-hang",
            price=Decimal("200000"),
            stock=0,
            is_active=True,
        )
        cls.p_inactive = Product.objects.create(
            category=cls.category,
            name="Sản phẩm ẩn",
            slug="san-pham-an",
            price=Decimal("500000"),
            stock=5,
            is_active=False,
        )

        cls.order = Order.objects.create(user=cls.user, status=Order.Status.PAID)
        OrderItem.objects.create(
            order=cls.order,
            product=cls.p_active_in_stock,
            quantity=2,
            unit_price=Decimal("15000000"),
        )
        OrderItem.objects.create(
            order=cls.order,
            product=cls.p_active_out_of_stock,
            quantity=3,
            unit_price=Decimal("200000"),
        )

    def test_product_queryset_active(self):
        active_ids = set(Product.objects.active().values_list("pk", flat=True))
        self.assertIn(self.p_active_in_stock.pk, active_ids)
        self.assertIn(self.p_active_out_of_stock.pk, active_ids)
        self.assertNotIn(self.p_inactive.pk, active_ids)

    def test_product_queryset_in_stock(self):
        in_stock_ids = set(Product.objects.in_stock().values_list("pk", flat=True))
        self.assertIn(self.p_active_in_stock.pk, in_stock_ids)
        self.assertIn(self.p_inactive.pk, in_stock_ids)
        self.assertNotIn(self.p_active_out_of_stock.pk, in_stock_ids)

    def test_product_queryset_with_sales(self):
        sold_map = dict(Product.objects.with_sales().values_list("pk", "sold"))
        self.assertEqual(sold_map[self.p_active_in_stock.pk], 2)
        self.assertEqual(sold_map[self.p_active_out_of_stock.pk], 3)
        self.assertEqual(sold_map[self.p_inactive.pk], 0)

    def test_product_queryset_listing_avoids_n_plus_one(self):
        with self.assertNumQueries(2):
            products = list(Product.objects.active().listing())
            for p in products:
                _ = p.category.name
                _ = [t.name for t in p.tags.all()]

    def test_order_total_and_price_display(self):
        prefetched_order = Order.objects.with_items().get(pk=self.order.pk)
        with self.assertNumQueries(0):
            self.assertEqual(prefetched_order.total, Decimal("30600000"))
        self.assertEqual(self.p_active_in_stock.price_display(), "15.000.000 đ")
