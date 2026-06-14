# api/v1/auth/urls.py
"""
URL-маршруты модуля аутентификации API v1.

Включает:
- Регистрацию
- Получение JWT токенов (login)
- Выход (logout)
- Обновление токенов
"""

from django.urls import path
from api.v1.auth.views import (
    RegisterView,
    LoginView,
    LogoutView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]