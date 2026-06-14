# api/v1/sessions/__init__.py
"""
Модуль управления сессиями пользователей API v1.

Назначение:
- Управление активными сессиями (устройствами).
- Blacklist refresh-токенов при logout.
- Просмотр и завершение сессий пользователя.

Используется:
- При logout с всех устройств.
- В профиле пользователя (список активных сессий).
"""

from api.v1.sessions.views import (
    SessionListView,
    SessionTerminateView,
    SessionTerminateAllView,
)

__all__ = [
    'SessionListView',
    'SessionTerminateView',
    'SessionTerminateAllView',
]