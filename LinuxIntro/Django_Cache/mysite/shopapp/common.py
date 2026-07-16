import json
from csv import DictReader
from io import TextIOWrapper
import xml.etree.ElementTree as ET

from django.contrib.auth.models import User

from .models import Product, Order


def save_csv_products(file, encoding):
    csv_file = TextIOWrapper(file, encoding=encoding)
    reader = DictReader(csv_file)

    products = [
        Product(**row)
        for row in reader
    ]
    Product.objects.bulk_create(products)
    return products


def _resolve_user(username: str) -> User:
    return User.objects.get(username=username.strip())


def _split_products(raw_products) -> list:
    if raw_products is None:
        return []
    if isinstance(raw_products, (list, tuple)):
        return list(raw_products)
    return [p.strip() for p in str(raw_products).split(";") if p.strip()]


def _create_order(data: dict) -> Order:
    order = Order.objects.create(
        delivery_address=data.get("delivery_address", "") or "",
        promocode=data.get("promocode", "") or "",
        user=_resolve_user(data["user"]),
    )
    product_ids = _split_products(data.get("products"))
    products = Product.objects.filter(pk__in=product_ids)
    order.products.set(products)
    return order


def save_csv_orders(file, encoding) -> list:
    csv_file = TextIOWrapper(file, encoding=encoding)
    reader = DictReader(csv_file)
    return [_create_order(row) for row in reader]


def save_json_orders(file, encoding) -> list:
    raw = file.read()
    if isinstance(raw, bytes):
        raw = raw.decode(encoding)
    data = json.loads(raw)
    items = data["orders"] if isinstance(data, dict) and "orders" in data else data
    return [_create_order(item) for item in items]


def save_xml_orders(file, encoding) -> list:
    tree = ET.parse(file)
    root = tree.getroot()
    orders = []
    for order_el in root.findall("order"):
        products_el = order_el.find("products")
        product_ids = (
            [p.text for p in products_el.findall("product")]
            if products_el is not None else []
        )
        data = {
            "user": order_el.findtext("user"),
            "delivery_address": order_el.findtext("delivery_address", default=""),
            "promocode": order_el.findtext("promocode", default=""),
            "products": product_ids,
        }
        orders.append(_create_order(data))
    return orders


def import_orders_from_file(uploaded_file, encoding: str = "utf-8") -> list:
    name = uploaded_file.name.lower()
    file = uploaded_file.file

    if name.endswith(".csv"):
        return save_csv_orders(file, encoding)
    elif name.endswith(".json"):
        return save_json_orders(file, encoding)
    elif name.endswith(".xml"):
        return save_xml_orders(file, encoding)
    raise ValueError(f"Неподдерживаемый формат файла: {uploaded_file.name}")
