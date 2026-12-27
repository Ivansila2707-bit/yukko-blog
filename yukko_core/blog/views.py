from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count
from django.shortcuts import redirect, render
from .models import Post, Comment, SiteSettings
from .forms import CommentForm, SiteSettingsForm


def studio_required(user):
    return user.is_active and user.is_staff


@user_passes_test(studio_required, login_url='/accounts/login/')
def studio_view(request):
    """Админ-панель дизайна: цвета, размеры и сайдбары без Django admin."""
    settings_obj = SiteSettings.load()
    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Дизайн сохранён! Обновите страницу сайта, чтобы увидеть результат.')
            return redirect('studio')
        messages.error(request, 'Проверьте значения формы — есть ошибки.')
    else:
        form = SiteSettingsForm(instance=settings_obj)

    dark_fields = [form[name] for name in SiteSettingsForm.COLOR_FIELDS if name.startswith('dark_')]
    light_fields = [form[name] for name in SiteSettingsForm.COLOR_FIELDS if name.startswith('light_')]
    size_fields = [form[n] for n in ('content_width', 'radius', 'shadow', 'font_size',
                                     'card_padding', 'image_height', 'title_size')]
    return render(request, 'blog/studio.html', {
        'form': form, 's': settings_obj,
        'dark_fields': dark_fields, 'light_fields': light_fields, 'size_fields': size_fields,
    })


class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['comment_count'] = Comment.objects.count()
        ctx['tags'] = (Post.objects.values('author__username')
                       .annotate(count=Count('id'))
                       .order_by('-count'))
        ctx['latest_comments'] = (Comment.objects
                                  .select_related('post', 'author')
                                  .order_by('-created_at')[:5])
        return ctx

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = CommentForm()
        ctx['comments'] = self.object.comments.all()
        ctx['related_posts'] = (Post.objects.exclude(pk=self.object.pk)
                                .order_by('-created_at')[:3])
        return ctx

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not request.user.is_authenticated:
            return redirect('account_login')
        if not request.user.is_active:
            messages.error(request, 'Ваш аккаунт заблокирован, комментирование недоступно.')
            return redirect('post_detail', pk=self.object.pk)
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.post = self.object
            c.author = request.user
            c.save()
            messages.success(request, 'Комментарий добавлен.')
        else:
            messages.error(request, 'Комментарий не может быть пустым.')
        return redirect('post_detail', pk=self.object.pk)