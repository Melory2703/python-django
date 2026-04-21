from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Product(models.Model):
    class Meta:
        ordering =["name", "price"]

    name = models.CharField(null=False, max_length=100)
    description = models.TextField(null=False, blank=True)
    price = models.DecimalField(
        default=0,
        max_digits=8,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ]
    )
    quantity = models.PositiveIntegerField(
        default=0,
        validators=[
            MaxValueValidator(100000),
        ]
        )
    created_at = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)

    objects = models.Manager()

    def __str__(self) -> str:
        return f"Product(pk={self.pk}, name={self.name!r})"


class Order(models.Model):
    delivery_address = models.TextField(null=True, blank=True)
    promocode = models.CharField(max_length=20, null=False, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    product = models.ManyToManyField(Product, related_name="orders")

    objects = models.Manager()
