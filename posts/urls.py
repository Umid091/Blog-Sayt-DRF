from django.urls import path
from .views import (PostListCreateView, PostDetailView,LikeView, FavoriteView, RecentlyViewedView,CommentView,CommentDetailView)

urlpatterns = [
    path('', PostListCreateView.as_view(), name='post-list-create'),
    path('<int:pk>/', PostDetailView.as_view(), name='post-detail'),
    path('like/<int:pk>/', LikeView.as_view(), name='post-like'),
    path('favorites/', FavoriteView.as_view(), name='favorites'),
    path('favorites/<int:pk>/', FavoriteView.as_view(), name='favorites'),
    path('recently-viewed/', RecentlyViewedView.as_view(), name='recently-viewed'),
    path('comments/<int:pk>/', CommentView.as_view(), name='comments'),
    path('comments-detail/<int:pk>/', CommentDetailView.as_view(), name='comment-detail'),
]