from django.urls import path
from .views import PostListView, PostDetailView, StudioView

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
    path('studio/', StudioView.as_view(), name='studio'),
]
