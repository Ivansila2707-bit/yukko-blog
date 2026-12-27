from django.db import models
from django.conf import settings
from django.contrib.auth.models import User


class Post(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст поста")
    image = models.ImageField("Картинка", upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Комментарий от {self.author} к «{self.post.title}»'


class SiteSettings(models.Model):
    SIDEBAR_CHOICES = [
        ('right', 'Справа'),
        ('left', 'Слева'),
        ('hidden', 'Скрыть сайдбар'),
    ]

    IMAGE_FIT_CHOICES = [
        ('cover', 'Обрезать под рамку (cover)'),
        ('contain', 'Вписать целиком (contain)'),
    ]

    # Контент виджета «О блоге»
    about_title = models.CharField("Заголовок блока «О блоге»", max_length=100, default="О блоге")
    about_text = models.TextField("Текст «О блоге»", default="Личный блог Yukko — заметки, мысли и картинки.")

    # Видимость и порядок виджетов
    show_about = models.BooleanField("Показывать «О блоге»", default=True)
    show_stats = models.BooleanField("Показывать «Статистику»", default=True)
    show_comments = models.BooleanField("Показывать «Свежие комментарии»", default=True)
    widgets_order = models.CharField("Порядок виджетов", max_length=100, default="about,stats,comments")

    # Расположение и размеры
    sidebar_position = models.CharField("Положение сайдбара", max_length=10, choices=SIDEBAR_CHOICES, default='right')
    container_width = models.PositiveIntegerField("Ширина контейнера (px)", default=1040)
    sidebar_width = models.PositiveIntegerField("Ширина боковой панели (px)", default=300)
    post_image_height = models.PositiveIntegerField("Высота картинок в ленте (px)", default=192)
    post_image_fit = models.CharField("Режим картинок в ленте", max_length=10, choices=IMAGE_FIT_CHOICES, default='cover')
    card_radius = models.PositiveIntegerField("Скругление карточек (px)", default=12)
    posts_gap = models.PositiveIntegerField("Отступ между постами (px)", default=24)

    # Элементы карточки поста
    show_comments_badge = models.BooleanField("Показывать счётчик комментариев в карточке", default=True)
    comments_icon_size = models.PositiveIntegerField("Размер значка комментариев (px)", default=13)
    show_readmore = models.BooleanField("Показывать «Открыть пост →»", default=True)

    # Цвета
    accent_dark = models.CharField("Акцент (тёмная тема)", max_length=20, default="#e0b084")
    accent_light = models.CharField("Акцент (светлая тема)", max_length=20, default="#9c6b3f")

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return "Настройки Yukko_blog"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def get_ordered_widgets(self):
        allowed = {'about': self.show_about, 'stats': self.show_stats, 'comments': self.show_comments}
        order = [w.strip() for w in self.widgets_order.split(',') if w.strip() in allowed]
        for key in allowed:
            if key not in order:
                order.append(key)
        return [w for w in order if allowed[w]]
