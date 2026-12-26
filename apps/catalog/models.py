from django.db import models
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.urls import reverse

from apps.core.models import TimeStampedModel
from .managers import ProductQuerySet


class Category(TimeStampedModel):
    name = models.CharField("Tên danh mục", max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Danh mục"
        verbose_name_plural = "Danh mục"

    def __str__(self):
        return self.name


class Tag(TimeStampedModel):
    name = models.CharField("Tên thẻ", max_length=50, unique=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Thẻ"
        verbose_name_plural = "Thẻ"

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    objects = ProductQuerySet.as_manager()

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    name = models.CharField("Tên sản phẩm", max_length=200)
    slug = models.SlugField(unique=True)
    price = models.DecimalField("Giá", max_digits=12, decimal_places=0)
    stock = models.PositiveIntegerField("Tồn kho", default=0)
    is_active = models.BooleanField("Đang bán", default=True)
    description = models.TextField("Mô tả", blank=True)
    image = models.ImageField("Hình ảnh", upload_to="products/", blank=True)
    note = models.TextField("Ghi chú", blank=True)
    tags = models.ManyToManyField(Tag, through="ProductTag", related_name="products", blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Sản phẩm"
        verbose_name_plural = "Sản phẩm"
        indexes = [models.Index(fields=["category", "price"], name="catalog_cat_price_idx")]
        constraints = [
            models.CheckConstraint(condition=models.Q(price__gte=0), name="catalog_price_gte_0"),
        ]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("catalog:detail", args=[self.slug])

    def is_available(self):
        return self.is_active and self.stock > 0

    def price_display(self):
        return f"{self.price:,.0f} đ".replace(",", ".")


class ProductTag(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="tag_links")
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE, related_name="product_links")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["product", "tag"], name="catalog_unique_product_tag"),
        ]

    def __str__(self):
        return f"{self.product} - {self.tag}"


class Review(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="reviews")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reviews")
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField("Nhận xét", blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Đánh giá"
        verbose_name_plural = "Đánh giá"
        constraints = [
            models.CheckConstraint(condition=models.Q(rating__gte=1, rating__lte=5), name="catalog_rating_1_5"),
            models.UniqueConstraint(fields=["product", "user"], name="catalog_unique_user_review"),
        ]

    def __str__(self):
        return f"{self.product} · {self.rating}/5"
