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

class SiteSettings(models.Model):
    """Настройки дизайна сайта, редактируются из админ-панели /studio/."""
    SINGLETON_ID = 1

    # Тёмная тема
    dark_bg = models.CharField("Тёмная: фон", max_length=7, default='#0f0d0b')
    dark_surface = models.CharField("Тёмная: карточки", max_length=7, default='#1f1a15')
    dark_text = models.CharField("Тёмная: текст", max_length=7, default='#ffffff')
    dark_muted = models.CharField("Тёмная: приглушённый", max_length=7, default='#d4c9b8')
    dark_line = models.CharField("Тёмная: границы", max_length=7, default='#3d352d')
    dark_accent = models.CharField("Тёмная: акцент", max_length=7, default='#e0b084')
    dark_accent_text = models.CharField("Тёмная: текст на акценте", max_length=7, default='#0f0d0b')

    # Светлая тема
    light_bg = models.CharField("Светлая: фон", max_length=7, default='#faf7f2')
    light_surface = models.CharField("Светлая: карточки", max_length=7, default='#ffffff')
    light_text = models.CharField("Светлая: текст", max_length=7, default='#2b2620')
    light_muted = models.CharField("Светлая: приглушённый", max_length=7, default='#6f6558')
    light_line = models.CharField("Светлая: границы", max_length=7, default='#e8e0d4')
    light_accent = models.CharField("Светлая: акцент", max_length=7, default='#9c6b3f')
    light_accent_text = models.CharField("Светлая: текст на акценте", max_length=7, default='#ffffff')

    # Размеры и форма
    radius = models.FloatField("Скругление, rem", default=0.75)
    shadow = models.FloatField("Тень (радиус размытия), px", default=30)
    font_size = models.FloatField("Размер шрифта, rem", default=1.0)
    content_width = models.IntegerField("Ширина контента, px", default=672)
    card_padding = models.FloatField("Отступ в карточках, rem", default=1.25)
    image_height = models.FloatField("Высота картинки поста, rem", default=16)
    title_size = models.FloatField("Размер заголовка поста, rem", default=1.25)

    # Сайдбары главной
    about_title = models.CharField("Левый сайдбар: заголовок", max_length=100, blank=True, default="О блоге")
    about_text = models.TextField("Левый сайдбар: текст", blank=True,
                                  default="Дневник Yukko — заметки, истории и картинки. "
                                          "Пишем для себя, читаем вместе.")
    show_tags = models.BooleanField("Левый сайдбар: блок тегов", default=True)
    show_stats = models.BooleanField("Левый сайдбар: статистика", default=True)
    banner_enabled = models.BooleanField("Правый сайдбар: баннер", default=False)
    banner_title = models.CharField("Баннер: заголовок", max_length=100, blank=True)
    banner_text = models.TextField("Баннер: текст", blank=True)
    banner_url = models.URLField("Баннер: ссылка", blank=True)

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self):
        return "Настройки сайта"

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=cls.SINGLETON_ID)
        return obj

    def as_css_vars(self, theme):
        """CSS-переменные выбранной темы ('dark' или 'light')."""
        p = lambda name: getattr(self, f'{theme}_{name}')
        return {
            '--bg': p('bg'),
            '--surface': p('surface'),
            '--text': p('text'),
            '--muted': p('muted'),
            '--line': p('line'),
            '--accent': p('accent'),
            '--accent-text': p('accent_text'),
        }

    def layout_css_vars(self):
        return {
            '--radius': f'{self.radius}rem',
            '--shadow-blur': f'{int(self.shadow)}px',
            '--font-size': f'{self.font_size}rem',
            '--content-width': f'{self.content_width}px',
            '--card-padding': f'{self.card_padding}rem',
            '--image-height': f'{self.image_height}rem',
            '--title-size': f'{self.title_size}rem',
        }


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Комментарий от {self.author} к «{self.post.title}»'