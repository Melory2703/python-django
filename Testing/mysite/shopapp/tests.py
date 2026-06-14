from string import ascii_letters
from random import choices

from django.conf import settings
from django.contrib.auth.models import User, Permission
from django.test import TestCase
from django.urls import reverse

from .models import Product, Order
from .utils import add_two_numbers


class AddTwoNumbersTestCase(TestCase):
    def test_add_two_numbers(self):
        result = add_two_numbers(2, 3)
        self.assertEqual(result, 5)


class ProductCreateViewTestCase(TestCase):
    def setUp(self) -> None:
        self.product_name = "".join(choices(ascii_letters, k=10))
        Product.objects.filter(name=self.product_name).delete()

    def test_create_product(self):
        response = self.client.post(
            reverse("shopapp:product_create"),
            {
                "name": self.product_name,
                "price": "17000.45",
                "description": "A good table",
                "discount": "7",
            }
        )
        self.assertRedirects(response, reverse("shopapp:products_list"))
        self.assertTrue(Product.objects.filter(name=self.product_name).exists())


class ProductDetailsViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.product = Product.objects.create(name="best product")

    @classmethod
    def tearDownClass(cls):
        cls.product.delete()

    # def setUp(self) -> None:
    #     self.product =  Product.objects.create(name="best product")
    #
    # def tearDown(self) -> None:
    #     self.product.delete()

    def test_get_product(self):
       response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
       self.assertEqual(response.status_code, 200)

    def test_get_product_and_check_content(self):
       response = self.client.get(
            reverse("shopapp:product_details", kwargs={"pk": self.product.pk})
        )
       self.assertContains(response, self.product.name)


class ProductsListViewTestVase(TestCase):
    fixtures = [
        'products-fixture.json',
    ]

    def test_products(self):
        response = self.client.get(reverse("shopapp:products_list"))
        for product in Product.objects.filter(archived=False).all():
            self.assertContains(response, product.name)
        self.assertQuerySetEqual(
            qs=Product.objects.filter(archived=False).all(),
            values=(p.pk for p in response.context["products"]),
            transform=lambda p: p.pk,
        )
        self.assertTemplateUsed(response, 'shopapp/products-list.html')


class OrdersListViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Diana", password="qwerty123")

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self) -> None:
        self.client.force_login(self.user)

    def test_orders_view(self):
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertContains(response, "Orders")

    def test_orders_view_not_authenticated(self):
        self.client.logout()
        response = self.client.get(reverse("shopapp:orders_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(str(settings.LOGIN_URL), response.url)


class ProductsExportViewTestCase(TestCase):
    fixtures = [
        'products-fixtures.json',
    ]

    def test_get_products_view(self):
        response = self.client.get(
            reverse('shopapp:products-export'),
        )
        self.assertEqual(response.status_code, 200)
        products = Product.objects.order_by("pk").all()
        expected_data = [
            {
                "pk": product.pk,
                "name": product.name,
                "price": str(product.price),
                "archived": product.archived,
             }
            for product in products
        ]
        products_data = response.json()
        self.assertEqual(
            products_data["products"],
            expected_data,
        )


class OrdersDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.user = User.objects.create_user(username="Diana", password="qwerty123")

        permission = Permission.objects.get(codename="view_order")
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()

    def setUp(self) -> None:
        self.client.force_login(self.user)

        self.product = Product.objects.create(name="Test Product", price=100)

        self.order = Order.objects.create(
            delivery_address="184630, Мурманская область, село Териберка",
            promocode="SALE2024",
            user=self.user
        )
        self.order.products.add(self.product)

    def tearDown(self):
        self.order.delete()
        self.product.delete()

    def test_orders_details(self):
        url = reverse("shopapp:order_details", kwargs={"pk": self.order.pk})
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.order.delivery_address)
        self.assertContains(response, self.order.promocode)

        element_in_context = response.context["order"]
        self.assertEqual(element_in_context.pk, self.order.pk)


class OrdersExportTestCase(TestCase):
    fixtures = [
        "users-fixtures.json",
        "products-fixtures.json",
        "orders-fixtures.json",
    ]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = User.objects.create_user(
            username="test_admin",
            password="password",
            is_staff=True
        )

    @classmethod
    def tearDownClass(cls):
        cls.user.delete()
        super().tearDownClass()

    def setUp(self) -> None:
        self.client.force_login(self.user)

    def test_get_orders_export(self):
        url = reverse("shopapp:order-export")
        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)

        data_from_endpoint = response.json()["orders"]

        orders = Order.objects.order_by("pk").all()
        expected_data = [
            {
                "pk": order.pk,
                "delivery_address": order.delivery_address,
                "promocode": order.promocode,
                "user": order.user.id,
                "products": [p.id for p in order.products.all()],
            }
            for order in orders
        ]

        print("\n" + "=" * 80)
        print("СРАВНЕНИЕ ДАННЫХ ЭКСПОРТА ЗАКАЗОВ")
        print("=" * 80)

        print(f"ДАННЫЕ ИЗ API (JSON):")
        print(data_from_endpoint)

        print("\n" + "-" * 80)

        print(f"ОСНОВНЫЕ ДАННЫЕ ИЗ БД:")
        print(expected_data)

        print("=" * 80)

        self.assertEqual(
            data_from_endpoint,
            expected_data,
            "Данные из API не совпадают с данными в базе данных!"
        )
