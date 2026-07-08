from django.core.management import BaseCommand
from django.db import transaction
from blogapp.models import Author, Category, Tag, Article


class Command(BaseCommand):
    help = "Заполнение базы данных данными для блога"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Начинаем заполнение базы данных...")

        categories_names = ["Программирование", "Лайфстайл", "Путешествия"]
        categories = [Category(name=name) for name in categories_names]
        Category.objects.bulk_create(categories)

        db_categories = Category.objects.all()

        tags_names = ["Python", "Django", "Советы", "Отпуск", "Web"]
        tags = [Tag(name=name) for name in tags_names]
        Tag.objects.bulk_create(tags)
        db_tags = Tag.objects.all()

        authors_data = [
            ("Иван Иванов", "Опытный разработчик на Python."),
            ("Мария Сидорова", "Путешественница и блогер.")
        ]
        authors = [Author(name=name, bio=bio) for name, bio in authors_data]
        Author.objects.bulk_create(authors)

        author1 = Author.objects.get(name="Иван Иванов")
        author2 = Author.objects.get(name="Мария Сидорова")

        articles_info = [
            {
                "title": "Введение в Django",
                "content": "Содержимое статьи про Джанго...",
                "author": author1,
                "category": db_categories[0],
                "tags_indices": [0, 1, 4]
            },
            {
                "title": "Почему Python крутой",
                "content": "Python — это язык с чистым синтаксисом...",
                "author": author1,
                "category": db_categories[0],
                "tags_indices": [0, 2]
            },
            {
                "title": "Как развернуть проект",
                "content": "Инструкция по деплою...",
                "author": author1,
                "category": db_categories[0],
                "tags_indices": [1, 4]
            },

            {
                "title": "Топ 5 мест в Италии",
                "content": "Италия прекрасна в любое время года...",
                "author": author2,
                "category": db_categories[2],
                "tags_indices": [3]
            },
            {
                "title": "Мой распорядок дня",
                "content": "Встаю в 6 утра, пью кофе...",
                "author": author2,
                "category": db_categories[1],
                "tags_indices": [2]
            },
        ]

        articles_to_create = [
            Article(
                title=info["title"],
                content=info["content"],
                author=info["author"],
                category=info["category"]
            )
            for info in articles_info
        ]

        created_articles = Article.objects.bulk_create(articles_to_create)

        self.stdout.write("Привязываем теги к статьям...")
        for i, article in enumerate(created_articles):
            tag_indices = articles_info[i]["tags_indices"]
            tags_to_add = [db_tags[idx] for idx in tag_indices]

            article.tags.set(tags_to_add)

        self.stdout.write(
            self.style.SUCCESS(f"Успешно создано: 2 автора, 3 категории, 5 тегов и {len(created_articles)} статей."))
