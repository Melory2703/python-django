from django.views.generic import ListView

from .models import Author, Category, Tag, Article


class BasedView(ListView):
    template_name = "blogapp/article_list.html"
    context_object_name = "articles"
    queryset = (
        Article.objects
        .select_related("author", "category")
        .prefetch_related("tags")
        .defer("content")
    )
