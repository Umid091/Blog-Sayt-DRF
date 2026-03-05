from django.urls import path
from .views import (
    SignUpView,
    LoginView,
    LogoutView,
    ProfileView,
    ProfileUpdateView,
    ChangePasswordView,
    TokenRefreshView
)

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile-update/', ProfileUpdateView.as_view(), name='profile-update'),
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),
    path('token-refresh/', TokenRefreshView.as_view(), name='token-refresh'),
]