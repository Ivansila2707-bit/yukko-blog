from django.db import models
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