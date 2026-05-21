from django import forms
from django.contrib.auth.models import User
from django_select2.forms import Select2MultipleWidget, Select2Widget

from .models import Product, Order


class AuditMixin:
    """
    Миксин для автоматического заполнения поля created_by.
    """

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.request and self.request.user.is_authenticated:
            if not instance.pk:
                instance.created_by = self.request.user

        if commit:
            instance.save()
            self.save_m2m()
        return instance


class ProductForm(AuditMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = "name", "price", "description", "discount"


class OrderForm(AuditMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = "delivery_address", "promocode", "user", "products"
        widgets = {
            'products': Select2MultipleWidget(attrs={'data-placeholder': 'Выберите товары'}),
            'user': Select2Widget(attrs={'data-placeholder': 'Выберите пользователя', 'style': 'width: 17%;'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['products'].queryset = Product.objects.filter(archived=False).only('id', 'name')
        self.fields['user'].queryset = User.objects.only('id', 'username')