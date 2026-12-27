from django.urls import path
from .views import PostListView, PostDetailView, studio_view

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
    path('studio/', studio_view, name='studio'),
]