# api/v1/users/__init__.py
"""
Модуль управления пользователями и профилем API v1.

Содержит:
- Получение и обновление профиля
- Управление настройками (тема, язык)
- Информацию о пользователе

Используется:
- В профиле и настройках PWA
- Для получения данных текущего пользователя
"""

from api.v1.users.views import (
    UserProfileView,
    UserSettingsView,
)

__all__ = [
    'UserProfileView',
    'UserSettingsView',
]