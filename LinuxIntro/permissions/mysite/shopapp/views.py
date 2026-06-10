import logging

from django.http import HttpResponse, HttpRequest, HttpResponseRedirect
from django.shortcuts import render, reverse, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import Group

from .forms import GroupForm
from .models import Product, Order

logger = logging.getLogger(__name__)


class LoggingMixin:
    def dispatch(self, request, *args, **kwargs):
        logger.info(f"--- Запрос: {request.method} на {request.path} (Пользователь: {request.user}) ---")
        return super().dispatch(request, *args, **kwargs)


class ShopIndexView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        context = {
        }
        return render(request, 'shopapp/shop-index.html', context=context)


class GroupsListView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        context = {
            "form": GroupForm(),
            "groups": Group.objects.prefetch_related('permissions').all(),
        }
        return render(request, 'shopapp/groups-list.html', context=context)

    def post(self, request: HttpRequest):
        form = GroupForm(request.POST)
        if form.is_valid():
            form.save()
        return redirect(request.path)


class ProductDetailsView(DetailView):
    template_name = "shopapp/products-details.html"
    model = Product
    context_object_name = "product"


class ProductsListView(ListView):
    template_name = "shopapp/products-list.html"
    context_object_name = "products"
    queryset = Product.objects.filter(archived=False)


class ProductCreateView(LoggingMixin, PermissionRequiredMixin, CreateView):
    # def test_func(self):
    #     # return self.request.user.groups.filter(name="secret-group").exists()
    #     return self.request.user.is_superuser
    permission_required = "shopapp.add_product"
    model = Product
    fields = "name", "price", "description", "discount"
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)

        logger.info(
            f"Товар успешно создан: '{self.object.name}' (ID: {self.object.pk}). "
            f"Автор: {self.request.user}"
        )
        return response


class ProductUpdateView(LoggingMixin, UserPassesTestMixin, UpdateView):
    model = Product
    fields = "name", "price", "description", "discount"
    template_name_suffix = "_update_form"

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True

        product = self.get_object()

        has_edit_perm = user.has_perm("shopapp.change_product")
        is_author = product.created_by == user
        result = has_edit_perm and is_author

        if not result:
            logger.warning(
                f"Отказ в редактировании: Пользователь {user} пытался изменить товар '{product.name}' (ID: {product.pk}), "
                f"но не имеет прав или не является автором!"
            )
        return result

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(
            f"Товар обновлен: '{self.object.name}' (ID: {self.object.pk}) пользователем {self.request.user}"
        )
        return response

    def form_invalid(self, form):
        logger.warning(
            f"Ошибка при обновлении товара '{self.get_object().name}' пользователем {self.request.user}. "
            f"Ошибки: {form.errors.as_json()}"
        )
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse(
            "shopapp:product_details",
            kwargs={"pk": self.object.pk},
        )


class ProductDeleteView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp:products_list")

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)


class OrdersListView(LoginRequiredMixin, ListView):
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )


class OrderDetailView(PermissionRequiredMixin, DetailView):
    permission_required = ["shopapp.view_order"]
    queryset = (
        Order.objects
        .select_related("user")
        .prefetch_related("products")
    )
