from django.db import migrations
from django.utils.text import slugify


def fill_slugs(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    products = Product.objects.using(schema_editor.connection.alias)
    used = set(products.exclude(slug="").values_list("slug", flat=True))
    for product in products.filter(slug="").order_by("pk").iterator():
        base = slugify(product.name)[:50] or f"product-{product.pk}"
        slug = base
        suffix = 1
        while slug in used:
            tail = f"-{suffix}"
            slug = base[:50 - len(tail)] + tail
            suffix += 1
        products.filter(pk=product.pk).update(slug=slug)
        used.add(slug)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_tag_producttag_product_tags_and_more")]
    operations = [migrations.RunPython(fill_slugs, migrations.RunPython.noop)]
