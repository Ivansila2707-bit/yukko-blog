from django.views.generic import ListView, DetailView, View
from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404
from django.core.exceptions import PermissionDenied
from .models import Post, Comment, SiteSettings
from .forms import PostForm, CommentForm, SiteSettingsForm


class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = CommentForm()
        ctx['comments'] = self.object.comments.all()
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


class StudioView(View):
    template_name = 'blog/studio.html'

    def dispatch(self, request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.username == 'super_user0011'):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def _build_context(self, settings_form=None, post_form=None):
        settings_obj = SiteSettings.get_solo()
        posts = Post.objects.all()
        return {
            'form': settings_form or SiteSettingsForm(instance=settings_obj),
            'post_form': post_form or PostForm(),
            'posts': posts,
            'latest_post': posts.first(),
        }

    def get(self, request):
        return render(request, self.template_name, self._build_context())

    def post(self, request):
        action = request.POST.get('action', 'save_settings')
        settings_obj = SiteSettings.get_solo()

        # 1. Создание нового поста
        if action == 'create_post':
            post_form = PostForm(request.POST, request.FILES)
            if post_form.is_valid():
                new_post = post_form.save(commit=False)
                new_post.author = request.user
                new_post.save()
                messages.success(request, f'Пост «{new_post.title}» опубликован.')
                return redirect('studio')
            messages.error(request, 'Заполните заголовок и текст поста.')
            return render(request, self.template_name, self._build_context(post_form=post_form))

        # 2. Удаление поста
        if action == 'delete_post':
            post_id = request.POST.get('post_id')
            post_to_delete = get_object_or_404(Post, pk=post_id)
            title = post_to_delete.title
            if post_to_delete.image:
                post_to_delete.image.delete(save=False)
            post_to_delete.delete()
            messages.success(request, f'Пост «{title}» удалён.')
            return redirect('studio')

        # 3. Сброс настроек оформления
        if 'reset_defaults' in request.POST or action == 'reset_defaults':
            settings_obj.delete()
            SiteSettings.get_solo()
            messages.success(request, 'Настройки оформления сброшены по умолчанию.')
            return redirect('studio')

        # 4. Сохранение настроек оформления
        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки сайта сохранены.')
            return redirect('studio')
        return render(request, self.template_name, self._build_context(settings_form=form))
