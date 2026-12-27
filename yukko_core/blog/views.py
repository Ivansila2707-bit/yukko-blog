from django.views.generic import ListView, DetailView, View
from django.contrib import messages
from django.shortcuts import redirect, render
from django.core.exceptions import PermissionDenied
from .models import Post, Comment, SiteSettings
from .forms import CommentForm, SiteSettingsForm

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

    def get(self, request):
        settings_obj = SiteSettings.get_solo()
        form = SiteSettingsForm(instance=settings_obj)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        settings_obj = SiteSettings.get_solo()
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
        return render(request, self.template_name, {'form': form})
