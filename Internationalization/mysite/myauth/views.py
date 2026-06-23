import logging

from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView, CreateView, DetailView, ListView, UpdateView
from django.contrib.auth.views import LogoutView
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils.translation import gettext_lazy as _, ngettext

from .forms import ProfileUpdateForm
from .models import Profile



logger = logging.getLogger(__name__)


class HelloView(View):
    welcome_message = _("Hello world!")

    def get(self, request: HttpRequest) -> HttpResponse:
        items_str = request.GET.get("items", 0)
        items = int(items_str)
        products_line = ngettext(
            "one product",
            "{count} products",
            items,
        )
        products_line = products_line.format(count=items)
        return HttpResponse(
            f"<h1>{self.welcome_message}</h1>"
            f"\n<h2>{products_line}</h2>"
        )


class LoggingMixin:
    def dispatch(self, request, *args, **kwargs):
        logger.info(f"--- Запрос: {request.method} на {request.path} (Пользователь: {request.user}) ---")
        return super().dispatch(request, *args, **kwargs)


class AboutMeView(LoggingMixin, LoginRequiredMixin, DetailView):
    template_name = "myauth/about-me.html"
    model = User

    def get_object(self, queryset=None):
        user = self.request.user
        logger.info(f"Пользователь {user} зашел на страницу 'О себе'.")
        return user


class UsersListView(LoggingMixin, ListView):
    template_name = "myauth/users-list.html"
    model = User
    context_object_name = "users"

    def get_queryset(self):
        queryset = super().get_queryset()
        logger.info(f"Пользователь {self.request.user} запросил список всех пользователей (всего: {queryset.count()}).")
        return queryset


class ProfileDetailView(LoggingMixin, DetailView):
    template_name = "myauth/profile-detail.html"
    model = User
    context_object_name = "user_detail"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        logger.info(
            f"Пользователь {self.request.user} просматривает детальный профиль пользователя: {obj.username} (ID: {obj.pk})")
        return obj


class ProfileUpdateView(LoggingMixin, LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Profile
    form_class = ProfileUpdateForm
    template_name = "myauth/profile-update.html"

    def get_success_url(self):
        return reverse_lazy("myauth:profile-detail", kwargs={"pk": self.object.user.pk})

    def test_func(self):
        profile = self.get_object()
        is_allowed = self.request.user.is_staff or self.request.user == profile.user

        if not is_allowed:
            logger.warning(
                f"Отказ в доступе: Пользователь {self.request.user} пытался редактировать чужой профиль {profile.user}!")
        else:
            logger.info(f"Проверка прав пройдена для {self.request.user} на редактирование профиля {profile.user}.")

        return is_allowed

    def form_valid(self, form):
        response = super().form_valid(form)
        logger.info(f"Профиль пользователя {self.object.user} успешно обновлен пользователем {self.request.user}.")
        return response

    def form_invalid(self, form):
        logger.error(f"Ошибка при обновлении профиля {self.get_object().user}. Ошибки формы: {form.errors.as_json()}")
        return super().form_invalid(form)


class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy("myauth:about-me")

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.create(user=self.object)

        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")

        logger.info(f"Форма валидна, пользователь {username} создан. Начинаем аутентификацию.")

        user = authenticate(
            self.request,
            username=username,
            password=password
        )
        if user is not None:
            login(request=self.request, user=user)
            logger.info(f"Пользователь {username} успешно авторизован.")
        else:
            logger.error(f"Ошибка: Не удалось аутентифицировать {username} (authenticate вернул None).")

        return response

    def form_invalid(self, form):
        logger.warning(f"Ошибка регистрации: данные формы невалидны. Ошибки: {form.errors.as_json()}")
        return super().form_invalid(form)


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == "GET":
        if request.user.is_authenticated:
            return redirect('/admin/')
        return render(request, 'myauth/login.html')

    username = request.POST["username"]
    password = request.POST["password"]

    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return redirect('/admin/')

    return render(request, 'myauth/login.html', {"error": "Invalid login credentials"})


class MyLogoutView(LogoutView):
    next_page = reverse_lazy("myauth:login")


def logout_view(request: HttpRequest):
    logout(request)
    return redirect(reverse("myauth:login"))


# @user_passes_test(lambda u: u.is_superuser)
def set_cookie_view(request: HttpRequest) -> HttpResponse:
    logger.info("Установка куки 'fizz' со значением 'buzz' для пользователя %s", request.user)

    response = HttpResponse("Cookie set")
    response.set_cookie("fizz", "buzz", max_age=3600)
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get("fizz", "default value")

    logger.info("Чтение куки 'fizz'. Получено значение: %r", value)

    return HttpResponse(f"Cookie value: {value!r}")


@permission_required("myauth.view_profile", raise_exception=True)
def set_session_view(request: HttpRequest) -> HttpResponse:
    logger.info("Запись в сессию 'foobar' значения 'spameggs' (ID сессии: %s)", request.session.session_key)

    request.session["foobar"] = "spameggs"
    return HttpResponse("Session set!")


@login_required
def get_session_view(request: HttpRequest) -> HttpResponse:
    value = request.session.get("foobar", "default value")

    logger.info("Чтение из сессии 'foobar'. Получено значение: %r", value)

    return HttpResponse(f"Session value: {value!r}")


class MyLogoutPage(LoggingMixin, View):
    def get(self, request: HttpRequest):
        logger.info(f"Пользователь {request.user} вышел из системы.")
        logout(request)
        return redirect('myauth:login')


class FooBarView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse({"foo": "bar", "spam": "eggs"})
