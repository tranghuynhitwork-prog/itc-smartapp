from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import render

from .selectors import order_list_queryset


@login_required
def order_list(request):
    orders = order_list_queryset()
    if not request.user.is_staff:
        orders = orders.filter(user=request.user)
    page = Paginator(orders, 20).get_page(request.GET.get("page"))
    return render(request, "orders/order_list.html", {"page_obj": page})
