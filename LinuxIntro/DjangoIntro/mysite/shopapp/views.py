from django.http import HttpResponse, HttpRequest
from django.shortcuts import render


def shop_index(request: HttpRequest):
    products = [
        {"name": "Laptop", "price": 1999, "in_stock": True},
        {"name": "Desktop", "price": 2999, "in_stock": False},
        {"name": "Smartphone", "price": 999, "in_stock": True}
    ]
    context ={
        "title": "Магазин",
        "products": products,
    }

    return render(request, "shopapp/shop-index.html", context=context)