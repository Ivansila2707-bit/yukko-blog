from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField("Аватар", upload_to='avatars/', blank=True, null=True)
    bio = models.CharField("О себе", max_length=200, blank=True, default="")

    def __str__(self):
        return f"Профиль {self.user.username}"


@receiver(post_save, sender=User)
def ensure_user_profile(sender, instance, created, **kwargs):
    UserProfile.objects.get_or_create(user=instance)


class Post(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст поста")
    image = models.ImageField("Картинка", upload_to='posts/', blank=True, null=True)
    created_at = models.DateTimeField("Дата публикации", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)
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
        ('both', 'Слева и справа (3 колонки)'),
        ('hidden', 'Скрыть сайдбар'),
    ]
    IMAGE_FIT_CHOICES = [
        ('cover', 'Обрезать по рамке (на всю ширину)'),
        ('blur_fill', 'Размытый фон по краям (как в Telegram)'),
        ('contain', 'Вписать целиком без обрезки'),
    ]
    BG_PATTERN_CHOICES = [
        ('glow', 'Мягкое свечение сверху'),
        ('dots', 'Сетка в точках'),
        ('grid', 'Тонкая сетка'),
        ('none', 'Чистый однотонный фон'),
    ]

    about_title = models.CharField("Заголовок блока «О блоге»", max_length=100, default="О блоге")
    about_text = models.TextField("Текст «О блоге»", default="Личный блог Yukko — заметки, мысли и картинки.")
    footer_text = models.CharField("Текст в подвале сайта", max_length=200, default="© 2026 Yukko_blog")

    show_left_nav = models.BooleanField("Показывать левую колонку с фильтрами", default=True)
    show_about = models.BooleanField("Показывать «О блоге»", default=True)
    show_stats = models.BooleanField("Показывать «Статистику»", default=True)
    show_comments = models.BooleanField("Показывать «Свежие комментарии»", default=True)
    widgets_order = models.CharField("Порядок виджетов", max_length=100, default="about,stats,comments")

    sidebar_position = models.CharField("Положение сайдбара", max_length=10, choices=SIDEBAR_CHOICES, default='both')
    bg_pattern = models.CharField("Фон страницы", max_length=15, choices=BG_PATTERN_CHOICES, default='glow')
    container_width = models.PositiveIntegerField("Ширина контейнера (px)", default=1500)
    left_sidebar_width = models.PositiveIntegerField("Ширина левого блока (px)", default=240)
    sidebar_width = models.PositiveIntegerField("Ширина правого блока (px)", default=310)
    post_image_height = models.PositiveIntegerField("Высота картинок в ленте (px)", default=240)
    post_image_fit = models.CharField("Режим картинок в ленте", max_length=15, choices=IMAGE_FIT_CHOICES, default='blur_fill')
    card_radius = models.PositiveIntegerField("Скругление карточек (px)", default=14)
    posts_gap = models.PositiveIntegerField("Отступ между постами (px)", default=24)

    show_comments_icon = models.BooleanField("Показывать счётчик комментариев в ленте", default=True)
    comments_icon_size = models.PositiveIntegerField("Размер значка комментариев (px)", default=14)
    show_readmore = models.BooleanField("Показывать кнопку «Открыть пост →»", default=True)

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
