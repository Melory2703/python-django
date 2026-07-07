from django.urls import path, include

from .views import BasedView


app_name = "blog"

urlpatterns = [
    path("articles/", BasedView.as_view(), name="articles_list")
]