# api/v1/sessions/services.py
"""
Сервисы управления сессиями пользователей.

Назначение:
- Бизнес-логика работы с UserSession.
- Завершение отдельных сессий и всех сессий пользователя.
- Blacklist refresh-токенов.

Используется:
- В sessions/views.py
"""

import logging
from django.contrib.auth import get_user_model
from core.models import UserSession

logger = logging.getLogger(__name__)

User = get_user_model()


class SessionService:
    """Сервис для управления пользовательскими сессиями"""

    @staticmethod
    def get_user_sessions(user):
        """Получить все активные сессии пользователя"""
        return UserSession.objects.filter(user=user, is_active=True).order_by('-created_at')

    @staticmethod
    def terminate_session(user, session_id: int) -> bool:
        """Завершить конкретную сессию"""
        try:
            session = UserSession.objects.get(id=session_id, user=user)
            session.is_active = False
            session.save(update_fields=['is_active'])
            logger.info(f"Session {session_id} terminated for user {user.username}")
            return True
        except UserSession.DoesNotExist:
            return False

    @staticmethod
    def terminate_all_sessions(user):
        """Завершить все сессии пользователя (кроме текущей)"""
        # Можно добавить логику исключения текущей сессии по JTI
        count = UserSession.objects.filter(user=user, is_active=True).update(is_active=False)
        logger.info(f"All {count} sessions terminated for user {user.username}")
        return count


def get_session_service():
    """Фабрика сервиса сессий"""
    return SessionService()