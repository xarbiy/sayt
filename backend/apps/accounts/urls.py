"""
Accounts - URL patterns
"""

from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # Auth
    path('register/',           views.RegisterView.as_view(),         name='auth-register'),
    path('login/',              views.LoginView.as_view(),            name='auth-login'),
    path('logout/',             views.LogoutView.as_view(),           name='auth-logout'),
    path('token/refresh/',      TokenRefreshView.as_view(),           name='token-refresh'),

    # Profile
    path('profile/',            views.ProfileView.as_view(),          name='profile'),
    path('profile/password/',   views.ChangePasswordView.as_view(),   name='change-password'),
    path('profile/<str:username>/', views.UserPublicProfileView.as_view(), name='public-profile'),

    # Dashboard & Leaderboard
    path('dashboard/',          views.DashboardStatsView.as_view(),   name='dashboard'),
    path('leaderboard/',        views.LeaderboardView.as_view(),      name='leaderboard'),
]
