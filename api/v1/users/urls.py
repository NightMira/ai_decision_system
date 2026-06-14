# api/v1/users/urls.py
"""
URL-маршруты для управления профилем и настройками пользователя.
"""

from django.urls import path
from api.v1.users.views import (
    UserProfileView,
    UserSettingsView,
)

urlpatterns = [
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('settings/', UserSettingsView.as_view(), name='user-settings'),
]