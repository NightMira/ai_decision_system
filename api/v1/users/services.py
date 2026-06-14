# api/v1/users/services.py
"""
Сервисы для работы с пользователями и их настройками.

Назначение:
- Бизнес-логика получения и обновления профиля и настроек.
- Интеграция с моделями User, Profile, UserSettings.
"""

import logging
from typing import Dict, Optional

from django.contrib.auth import get_user_model
from core.models import UserSettings, Profile

logger = logging.getLogger(__name__)

User = get_user_model()


class UserService:
    """Сервис для работы с данными пользователя"""

    @staticmethod
    def get_user_profile(user) -> Dict:
        """Получить полный профиль пользователя"""
        data = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": getattr(user, 'full_name', ''),
            "is_verified": getattr(user, 'is_verified', False),
            "date_joined": user.date_joined.isoformat() if user.date_joined else None,
        }

        # Добавляем данные профиля
        if hasattr(user, 'profile'):
            profile = user.profile
            data.update({
                "avatar": profile.avatar.url if profile.avatar else None,
                "bio": getattr(profile, 'bio', ''),
            })

        # Добавляем настройки
        if hasattr(user, 'settings'):
            settings = user.settings
            data["settings"] = {
                "theme": settings.theme,
                "language": settings.language,
            }

        return data

    @staticmethod
    def update_settings(user, theme: Optional[str] = None, language: Optional[str] = None) -> Dict:
        """Обновить настройки пользователя"""
        settings, _ = UserSettings.objects.get_or_create(user=user)

        updated = {}
        if theme:
            settings.theme = theme
            updated['theme'] = theme
        if language:
            settings.language = language
            updated['language'] = language

        if updated:
            settings.save(update_fields=list(updated.keys()) + ['updated_at'])

        return {"theme": settings.theme, "language": settings.language}


def get_user_service():
    """Фабрика сервиса пользователей"""
    return UserService()