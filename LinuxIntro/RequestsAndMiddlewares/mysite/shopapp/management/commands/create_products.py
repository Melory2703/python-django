from django.core.management import BaseCommand

from LinuxIntro.CBV.mysite.shopapp.models import Product

class Command(BaseCommand):
    """
    Creates products
    """

    def handle(self, *args, **options):
        self.stdout.write("Create products")

        products_names = [
            {
                "name": "Laptop",
                "description": "15.6-inch ultrabook with Intel i7, 16GB RAM, 512GB SSD, perfect for work and gaming.",
                "price": 1299,
                "quantity": 25,
            },
            {
                "name": "Desktop",
                "description": "High-performance gaming PC with RTX 4070, AMD Ryzen 7, 32GB RAM, 1TB NVMe SSD.",
                "price": 1899,
                "quantity": 12,
            },
            {
                "name": "Smartphone",
                "description": "Flagship Android phone with 6.7-inch AMOLED, Snapdragon 8 Gen 3, 12GB RAM, 256GB storage.",
                "price": 899,
                "quantity": 80,
            },
        ]

        for product_data in products_names:
            product, created = Product.objects.get_or_create(
                name=product_data["name"]
            )

            product.description = product_data["description"]
            product.price = product_data["price"]
            product.quantity = product_data["quantity"]
            product.save()

            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} product {product.name}")

        self.stdout.write(self.style.SUCCESS("Products created"))
