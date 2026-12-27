from django.urls import path
from .views import PostListView, PostDetailView, StudioView, DeleteCommentView, ProfileView

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
    path('comment/<int:pk>/delete/', DeleteCommentView.as_view(), name='delete_comment'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('studio/', StudioView.as_view(), name='studio'),
]
