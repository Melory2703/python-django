from django.contrib import admin
from .models import Author, Category, Tag, Article

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'pub_date')
    list_filter = ('category', 'author')
    search_fields = ('title', 'content')
