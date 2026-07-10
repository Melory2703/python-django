from django.urls import path, include

from .views import BasedView, ArticlesListView, ArticlesDetailView, LatestArticlesFeed


app_name = "blogapp"

urlpatterns = [
    # path("articles/", BasedView.as_view(), name="articles_list"),
    path("articles/", ArticlesListView.as_view(), name="articles"),
    path("articles/<int:pk>/", ArticlesDetailView.as_view(), name="article"),
    path("articles/latest/feed/", LatestArticlesFeed(), name="articles-feed"),
]