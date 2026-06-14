# api/v1/auth/__init__.py
"""
Модуль аутентификации API v1.

Содержит:
- Views для регистрации, входа и выхода
- Сериализаторы
- Сервисы
- Управление JWT токенами

Это основной модуль для работы с пользователями через API.
"""

from api.v1.auth.views import (
    RegisterView,
    LoginView,
    LogoutView,
)

__all__ = [
    'RegisterView',
    'LoginView',
    'LogoutView',
]