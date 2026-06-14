# core/models/__init__.py
"""
Экспорт всех моделей проекта.

Используется для удобного импорта:
from core.models import User, Chat, AIResponse и т.д.
"""

from .user import CustomUser as User, UserSettings, UserSession
from .profile import Profile
from .chat import Chat, UserRequest, MessageReaction
from .response import AIResponse
from .feedback import Feedback
from .log import Log

__all__ = [
    # Пользователь и связанные
    'User',
    'UserSettings',
    'UserSession',
    'Profile',

    # Чаты и сообщения
    'Chat',
    'UserRequest',
    'MessageReaction',

    # Ответы AI
    'AIResponse',

    # Обратная связь и логи
    'Feedback',
    'Log',
]