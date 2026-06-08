import logging

from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView


logger = logging.getLogger(__name__)


class AboutMeView(TemplateView):
    template_name = "myauth/about-me.html"


class LoggingMixin:
    def dispatch(self, request, *args, **kwargs):
        logger.info(f"--- Запрос: {request.method} на {request.path} (Пользователь: {request.user}) ---")
        return super().dispatch(request, *args, **kwargs)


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


def logout_view(request: HttpRequest):
    logout(request)
    return redirect(reverse("myauth:login"))


def set_cookie_view(request: HttpRequest) -> HttpResponse:
    logger.info("Установка куки 'fizz' со значением 'buzz' для пользователя %s", request.user)

    response = HttpResponse("Cookie set")
    response.set_cookie("fizz", "buzz", max_age=3600)
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get("fizz", "default value")

    logger.info("Чтение куки 'fizz'. Получено значение: %r", value)

    return HttpResponse(f"Cookie value: {value!r}")


def set_session_view(request: HttpRequest) -> HttpResponse:
    logger.info("Запись в сессию 'foobar' значения 'spameggs' (ID сессии: %s)", request.session.session_key)

    request.session["foobar"] = "spameggs"
    return HttpResponse("Session set!")


def get_session_view(request: HttpRequest) -> HttpResponse:
    value = request.session.get("foobar", "default value")

    logger.info("Чтение из сессии 'foobar'. Получено значение: %r", value)

    return HttpResponse(f"Session value: {value!r}")


class MyLogoutPage(LoggingMixin, View):
    def get(self, request: HttpRequest):
        logger.info(f"Пользователь {request.user} вышел из системы.")
        logout(request)
        return redirect('myauth:login')

