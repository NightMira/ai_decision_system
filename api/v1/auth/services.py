# api/v1/auth/services.py
"""
Сервисы аутентификации API v1.

Назначение:
- Бизнес-логика регистрации, создания профиля и настроек.
- Подготовка данных после успешной регистрации.

Используется:
- В auth/views.py

Не содержит:
- Прямую работу с JWT (это в tokens.py).
- HTML-логику.
"""

import logging
from django.contrib.auth import get_user_model
from core.models import Profile, UserSettings

logger = logging.getLogger(__name__)

User = get_user_model()


class AuthService:
    """Сервис для работы с аутентификацией и связанными моделями"""

    @staticmethod
    def create_user_profile_and_settings(user):
        """
        Создаёт Profile и UserSettings после регистрации пользователя.
        """
        try:
            Profile.objects.get_or_create(
                user=user,
                defaults={"email": user.email}
            )
            UserSettings.objects.get_or_create(user=user)
            logger.info(f"Created profile and settings for user {user.username}")
        except Exception as e:
            logger.error(f"Failed to create profile/settings for {user.username}: {e}")


def get_auth_service():
    """Фабрика сервиса (для удобства тестирования и расширения)"""
    return AuthService()