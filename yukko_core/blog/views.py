import io
import os
import zipfile
from django.conf import settings
from django.views.generic import ListView, DetailView, View
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, render, get_object_or_404
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone
from .models import Post, Comment, SiteSettings, UserProfile
from .forms import CommentForm, SiteSettingsForm, PostForm, UserProfileForm


class PostListView(ListView):
    model = Post
    template_name = 'blog/post_list.html'
    context_object_name = 'posts'

    def get_queryset(self):
        qs = Post.objects.select_related('author', 'author__profile').prefetch_related('comments').all()
        flt = self.request.GET.get('filter', 'all')
        if flt == 'media':
            qs = qs.exclude(image='').exclude(image__isnull=True)
        elif flt == 'text':
            qs = qs.filter(image='') | qs.filter(image__isnull=True)
        elif flt == 'popular':
            qs = qs.annotate(num_comments=Count('comments')).order_by('-num_comments', '-created_at')
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['active_filter'] = self.request.GET.get('filter', 'all')
        return ctx


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/post_detail.html'
    context_object_name = 'post'

    def get_queryset(self):
        return Post.objects.select_related('author', 'author__profile')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = CommentForm()
        ctx['comments'] = self.object.comments.select_related('author', 'author__profile').all()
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


class DeleteCommentView(View):
    def post(self, request, pk):
        comment = get_object_or_404(Comment, pk=pk)
        is_owner = request.user.is_authenticated and request.user.username == 'super_user0011'
        if not (is_owner or (request.user.is_authenticated and comment.author == request.user)):
            raise PermissionDenied
        post_pk = comment.post.pk
        comment.delete()
        messages.success(request, 'Комментарий удалён.')
        return redirect('post_detail', pk=post_pk)


class ProfileView(LoginRequiredMixin, View):
    template_name = 'blog/profile.html'

    def get(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        form = UserProfileForm(instance=profile)
        return render(request, self.template_name, {'form': form, 'profile': profile})

    def post(self, request):
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if request.POST.get('clear_avatar') == '1' and profile.avatar:
            profile.avatar.delete(save=False)
            profile.avatar = None
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлён.')
            return redirect('profile')
        return render(request, self.template_name, {'form': form, 'profile': profile})


class StudioView(View):
    template_name = 'blog/studio.html'

    def dispatch(self, request, *args, **kwargs):
        if not (request.user.is_authenticated and request.user.username == 'super_user0011'):
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def _render_studio(self, request, settings_form, post_form, editing_post=None, active_tab='design'):
        posts = Post.objects.all()
        return render(request, self.template_name, {
            'form': settings_form,
            'post_form': post_form,
            'editing_post': editing_post,
            'posts': posts,
            'active_tab': active_tab,
        })

    def get(self, request):
        settings_obj = SiteSettings.get_solo()
        edit_id = request.GET.get('edit_post')
        editing_post = None
        active_tab = request.GET.get('tab', 'design')
        if edit_id:
            editing_post = get_object_or_404(Post, pk=edit_id)
            post_form = PostForm(instance=editing_post)
            active_tab = 'posts'
        else:
            post_form = PostForm()
        return self._render_studio(
            request,
            SiteSettingsForm(instance=settings_obj),
            post_form,
            editing_post=editing_post,
            active_tab=active_tab,
        )

    def post(self, request):
        settings_obj = SiteSettings.get_solo()
        action = request.POST.get('action', 'save_settings')

        if action == 'download_backup':
            buf = io.BytesIO()
            db_path = settings.DATABASES['default']['NAME']
            media_root = str(settings.MEDIA_ROOT)
            with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
                if os.path.exists(db_path):
                    zf.write(db_path, arcname='db.sqlite3')
                if os.path.exists(media_root):
                    for root, _, files in os.walk(media_root):
                        for fname in files:
                            full_path = os.path.join(root, fname)
                            rel_path = os.path.relpath(full_path, media_root)
                            zf.write(full_path, arcname=os.path.join('media', rel_path))
            buf.seek(0)
            stamp = timezone.now().strftime('%Y%m%d_%H%M')
            response = HttpResponse(buf.getvalue(), content_type='application/zip')
            response['Content-Disposition'] = f'attachment; filename="yukko_backup_{stamp}.zip"'
            return response

        if action == 'create_post':
            post_form = PostForm(request.POST, request.FILES)
            if post_form.is_valid():
                new_post = post_form.save(commit=False)
                new_post.author = request.user
                new_post.save()
                messages.success(request, f'Пост «{new_post.title}» опубликован.')
                return redirect('/studio/?tab=posts')
            messages.error(request, 'Проверьте заполнение полей поста.')
            return self._render_studio(request, SiteSettingsForm(instance=settings_obj), post_form, active_tab='posts')

        if action == 'edit_post':
            post_obj = get_object_or_404(Post, pk=request.POST.get('post_id'))
            if request.POST.get('remove_image') == '1' and post_obj.image:
                post_obj.image.delete(save=False)
                post_obj.image = None
            post_form = PostForm(request.POST, request.FILES, instance=post_obj)
            if post_form.is_valid():
                post_form.save()
                messages.success(request, f'Пост «{post_obj.title}» обновлён.')
                return redirect('/studio/?tab=posts')
            messages.error(request, 'Ошибка при сохранении изменений поста.')
            return self._render_studio(request, SiteSettingsForm(instance=settings_obj), post_form, editing_post=post_obj, active_tab='posts')

        if action == 'delete_post':
            post_obj = get_object_or_404(Post, pk=request.POST.get('post_id'))
            title = post_obj.title
            if post_obj.image:
                post_obj.image.delete(save=False)
            post_obj.delete()
            messages.success(request, f'Пост «{title}» удалён.')
            return redirect('/studio/?tab=posts')

        if 'reset_defaults' in request.POST:
            settings_obj.delete()
            SiteSettings.get_solo()
            messages.success(request, 'Настройки сброшены по умолчанию.')
            return redirect('studio')

        form = SiteSettingsForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Настройки сайта сохранены.')
            return redirect('studio')
        return self._render_studio(request, form, PostForm(), active_tab='design')
