from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.shortcuts import redirect
from .models import Post, Comment
from .forms import CommentForm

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