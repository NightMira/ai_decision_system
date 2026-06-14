# api/v1/chats/__init__.py
"""
Модуль управления чатами API v1.

Содержит:
- CRUD операции с чатами
- Управление историей сообщений
- Поиск по чатам

Это основной модуль для работы с диалогами пользователя.
"""

from api.v1.chats.views import (
    ChatListView,
    ChatDetailView,
    ChatPinView,
)

__all__ = [
    'ChatListView',
    'ChatDetailView',
    'ChatPinView',
]