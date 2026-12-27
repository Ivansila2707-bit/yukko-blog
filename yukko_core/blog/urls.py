from django.urls import path
from .views import PostListView, PostDetailView, StudioView, ToggleLikeView

urlpatterns = [
    path('', PostListView.as_view(), name='post_list'),
    path('post/<int:pk>/', PostDetailView.as_view(), name='post_detail'),
    path('post/<int:pk>/like/', ToggleLikeView.as_view(), name='toggle_like'),
    path('studio/', StudioView.as_view(), name='studio'),
]
