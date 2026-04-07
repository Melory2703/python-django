from django.http import HttpResponse, HttpRequest
from django.shortcuts import render

from .models import Product, Order


def shop_index(request: HttpRequest):
    products = [
        {"name": "Laptop", "price": 1999, "in_stock": True},
        {"name": "Desktop", "price": 2999, "in_stock": False},
        {"name": "Smartphone", "price": 999, "in_stock": True}
    ]
    context = {
        "title": "Магазин",
        "products": products,
    }

    return render(request, "shopapp/shop-index.html", context=context)


def products_list(request: HttpRequest):
    context = {
        "products": Product.objects.filter(archived=False),
    }
    return render(request, "shopapp/products-list.html", context=context)


def orders_list(request: HttpRequest):
    context = {
        "orders": Order.objects.select_related("user").prefetch_related("product").all(),
    }
    return render(request, "shopapp/orders-list.html", context=context)
