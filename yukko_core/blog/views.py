from django.views.generic import ListView, DetailView, View
from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import JsonResponse
from .models import Post, Comment, SiteSettings
from .forms import CommentForm, SiteSettingsForm, PostCreateForm

class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        qs = super().get_queryset().annotate(comments_total=Count('comments', distinct=True), likes_total=Count('likes', distinct=True))
        f = self.request.GET.get('filter', 'all')
        q = self.request.GET.get('q', '').strip()
        tag = self.request.GET.get('tag', '').strip()

        if f == 'media':
            qs = qs.exclude(image='').exclude(image__isnull=True)
        elif f == 'text':
            qs = qs.filter(Q(image='') | Q(image__isnull=True))
        elif f == 'popular':
            qs = qs.order_by('-likes_total', '-comments_total', '-created_at')

        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(content__icontains=q) | Q(tags__icontains=q))
        if tag:
            qs = qs.filter(tags__icontains=tag)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_filter'] = self.request.GET.get('filter', 'all')
        ctx['search_query'] = self.request.GET.get('q', '').strip()
        ctx['active_tag'] = self.request.GET.get('tag', '').strip()
        return ctx

class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = CommentForm()
        ctx['comments'] = self.object.comments.all()
        ctx['is_liked'] = (
            self.request.user.is_authenticated
            and self.object.likes.filter(pk=self.request.user.pk).exists()
        )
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

class ToggleLikeView(View):
    def post(self, request, pk):
        if not request.user.is_authenticated:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'error': 'login_required'}, status=401)
            return redirect('account_login')
        post = get_object_or_404(Post, pk=pk)
        if post.likes.filter(pk=request.user.pk).exists():
            post.likes.remove(request.user)
            liked = False
        else:
            post.likes.add(request.user)
            liked = True
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'liked': liked, 'count': post.likes.count()})
        return redirect(request.META.get('HTTP_REFERER', 'post_list'))

class StudioView(View):
    template_name = 'blog/studio.html'

    def dispatch(self, request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.username == 'super_user0011'):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def _render_studio(self, request, settings_form=None, post_form=None):
        settings_obj = SiteSettings.get_solo()
        posts = Post.objects.all()
        return render(request, self.template_name, {
            'form': settings_form or SiteSettingsForm(instance=settings_obj),
            'post_form': post_form or PostCreateForm(),
            'posts': posts,
            'latest_post': posts.first(),
        })

    def get(self, request):
        return self._render_studio(request)

    def post(self, request):
        settings_obj = SiteSettings.get_solo()
        action = request.POST.get('action', 'save_settings')

        if 'reset_defaults' in request.POST:
            settings_obj.delete()
            SiteSettings.get_solo()
            messages.success(request, 'Настройки сброшены по умолчанию.')
            return redirect('studio')

        if action == 'create_post':
            post_form = PostCreateForm(request.POST, request.FILES)
            if post_form.is_valid():
                new_post = post_form.save(commit=False)
                new_post.author = request.user
                new_post.save()
                messages.success(request, f'Пост «{new_post.title}» опубликован.')
                return redirect('studio')
            messages.error(request, 'Проверьте поля поста.')
            return self._render_studio(request, post_form=post_form)

        if action == 'delete_post':
            post_id = request.POST.get('post_id')
            post = get_object_or_404(Post, pk=post_id)
            title = post.title
            if post.image:
                post.image.delete(save=False)
            post.delete()
            messages.success(request, f'Пост «{title}» удалён.')
            return redirect('studio')

        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки сайта сохранены.')
            return redirect('studio')
        return self._render_studio(request, settings_form=form)
