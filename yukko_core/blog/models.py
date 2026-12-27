from django.db import models
from django.conf import settings
from django.contrib.auth.models import User

class Post(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст поста")
    tags = models.CharField("Теги (через запятую)", max_length=200, blank=True, default="")
    image = models.ImageField("Картинка", upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор")
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_posts', blank=True)

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_tags_list(self):
        return [t.strip() for t in self.tags.split(',') if t.strip()]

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
        ('both', 'Три колонки (слева + справа)'),
        ('right', 'Две колонки (сайдбар справа)'),
        ('left', 'Две колонки (сайдбар слева)'),
        ('hidden', 'Одна колонка (без сайдбаров)'),
    ]

    IMAGE_FIT_CHOICES = [
        ('cover', 'Обрезать под рамку (cover)'),
        ('blur_fill', 'Размытый фон по краям (как в Telegram)'),
        ('contain', 'Вписать целиком без размытия (contain)'),
    ]

    BG_PATTERN_CHOICES = [
        ('none', 'Чистый однотонный фон'),
        ('glow', 'Мягкое свечение сверху'),
        ('dots', 'Сетка в точках'),
        ('grid', 'Тонкая архитектурная сетка'),
    ]

    # Контент виджета «О блоге» и футера
    about_title = models.CharField("Заголовок блока «О блоге»", max_length=100, default="О блоге")
    about_text = models.TextField("Текст «О блоге»", default="Личный блог Yukko — заметки, мысли и картинки.")
    footer_text = models.CharField("Текст в подвале", max_length=160, default="Yukko_blog")

    # Видимость и порядок правых виджетов
    show_about = models.BooleanField("Показывать «О блоге»", default=True)
    show_stats = models.BooleanField("Показывать «Статистику»", default=True)
    show_comments = models.BooleanField("Показывать «Свежие комментарии»", default=True)
    widgets_order = models.CharField("Порядок виджетов", max_length=100, default="about,stats,comments")

    # Левый сайдбар, поиск и теги
    show_left_nav = models.BooleanField("Показывать левую панель фильтров", default=True)
    show_search = models.BooleanField("Показывать поиск в левой панели", default=True)
    show_tags = models.BooleanField("Показывать облако тегов", default=True)
    left_sidebar_width = models.PositiveIntegerField("Ширина левой колонки (px)", default=240)

    # Расположение и размеры
    sidebar_position = models.CharField("Схема колонок", max_length=10, choices=SIDEBAR_CHOICES, default='both')
    bg_pattern = models.CharField("Фон страницы", max_length=15, choices=BG_PATTERN_CHOICES, default='glow')
    container_width = models.PositiveIntegerField("Ширина контейнера (px)", default=1520)
    sidebar_width = models.PositiveIntegerField("Ширина правой колонки (px)", default=310)
    post_image_height = models.PositiveIntegerField("Высота картинок в ленте (px)", default=260)
    post_image_fit = models.CharField("Режим картинок в ленте", max_length=12, choices=IMAGE_FIT_CHOICES, default='blur_fill')
    card_radius = models.PositiveIntegerField("Скругление карточек (px)", default=14)
    posts_gap = models.PositiveIntegerField("Отступ между постами (px)", default=24)

    # Элементы карточки поста
    show_likes = models.BooleanField("Показывать кнопку лайков", default=True)
    show_comments_badge = models.BooleanField("Показывать значок комментариев", default=True)
    comments_icon_size = models.PositiveIntegerField("Размер значка комментариев (px)", default=14)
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
