from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from unittest.mock import patch

from apps.catalog.models import Category, Product
from apps.orders.models import Order, OrderItem
from apps.orders.services import place_order
from apps.orders.views import order_list
from apps.orders import reports
from apps.catalog.models import Review


class OrderListQueryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="student")
        category = Category.objects.create(name="Demo", slug="demo")
        products = [
            Product.objects.create(category=category, name=f"Product {i}", slug=f"p-{i}", price=100)
            for i in range(2)
        ]
        for _ in range(5):
            order = Order.objects.create(user=cls.user)
            OrderItem.objects.bulk_create([
                OrderItem(order=order, product=product, quantity=1, unit_price=product.price)
                for product in products
            ])

    def test_order_list_uses_three_queries(self):
        request = RequestFactory().get("/orders/")
        request.user = self.user
        with self.assertNumQueries(3):
            response = order_list(request)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Product 0", count=5)


class PlaceOrderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="buyer")
        category = Category.objects.create(name="Demo", slug="demo")
        cls.first = Product.objects.create(category=category, name="First", slug="first", price=100, stock=5)
        cls.second = Product.objects.create(category=category, name="Second", slug="second", price=200, stock=3)

    def test_success(self):
        order = place_order(self.user, {self.first.pk: 2, self.second.pk: 1})
        self.first.refresh_from_db()
        self.second.refresh_from_db()
        self.assertEqual((self.first.stock, self.second.stock), (3, 2))
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(order.total, 400)

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            place_order(self.user, {self.first.pk: 6})
        self.first.refresh_from_db()
        self.assertEqual(self.first.stock, 5)
        self.assertFalse(Order.objects.exists())

    def test_failure_rolls_back_stock_and_order(self):
        create_item = OrderItem.objects.create
        calls = 0

        def fail_second_item(**kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise RuntimeError("Lỗi ghi dòng đơn")
            return create_item(**kwargs)

        with patch("apps.orders.services.OrderItem.objects.create", side_effect=fail_second_item):
            with self.assertRaises(RuntimeError):
                place_order(self.user, {self.first.pk: 2, self.second.pk: 1})
        self.first.refresh_from_db()
        self.second.refresh_from_db()
        self.assertEqual((self.first.stock, self.second.stock), (5, 3))
        self.assertFalse(Order.objects.exists())
        self.assertFalse(OrderItem.objects.exists())


class ReportQueryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="report-buyer")
        category = Category.objects.create(name="Reports", slug="reports")
        cls.product = Product.objects.create(category=category, name="Book", slug="book", price=100)
        cls.order = Order.objects.create(user=cls.user, status=Order.Status.COMPLETED)
        OrderItem.objects.create(order=cls.order, product=cls.product, quantity=2, unit_price=100)
        Review.objects.create(user=cls.user, product=cls.product, rating=4)

    def test_reports_use_one_query_each(self):
        for report in (
            reports.category_product_counts, reports.revenue_by_category,
            reports.top_selling_products, reports.average_product_ratings,
            reports.top_customers, reports.monthly_revenue,
        ):
            with self.subTest(report=report.__name__):
                with self.assertNumQueries(1):
                    rows = list(report())
                self.assertEqual(len(rows), 1)

    def test_report_values(self):
        self.assertEqual(reports.top_selling_products().first()["quantity_sold"], 2)
        self.assertEqual(reports.average_product_ratings().first().avg_rating, 4)
        customer = reports.top_customers().first()
        self.assertEqual(customer.spent, 200)
        self.assertEqual(customer.last_order_id, self.order.pk)
        self.assertEqual(reports.monthly_revenue().first()["revenue"], 200)
