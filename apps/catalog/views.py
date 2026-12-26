from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from .forms import ProductSearchForm
from .models import Category, Product
from .services import search_products


def product_list(request):
    form = ProductSearchForm(request.GET)
    products = search_products(**form.cleaned_data) if form.is_valid() else search_products().none()
    page = Paginator(products, 8).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "catalog/product_list.html", {
        "form": form,
        "page_obj": page,
        "filter_query": query.urlencode(),
        "categories": Category.objects.all(),
    })


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.active().listing(), slug=slug)
    return render(request, "catalog/product_detail.html", {"product": product})
