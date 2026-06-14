# api/v1/services/notification_service.py
"""
Централизованный сервис уведомлений.
Единая точка отправки всех видов уведомлений (toast, email, in-app, push и т.д.).
"""

from typing import Dict, Any, Optional, List
import logging

from django.contrib.auth.models import User
from django.contrib import messages

logger = logging.getLogger(__name__)


class NotificationService:
    """
    Сервис уведомлений — Single Responsibility: только отправка уведомлений.
    """

    @staticmethod
    def send_toast(
        request,
        message: str,
        level: str = "success",
        timeout: int = 4500
    ):
        """
        Отправить toast-уведомление через Django messages.
        """
        level_map = {
            "success": messages.SUCCESS,
            "error": messages.ERROR,
            "warning": messages.WARNING,
            "info": messages.INFO,
        }

        messages.add_message(
            request,
            level_map.get(level, messages.INFO),
            message
        )

    @staticmethod
    def send_in_app(
        user: User,
        title: str,
        message: str,
        notification_type: str = "info",
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Внутриприкладное уведомление (для WebSocket / PWA в будущем).
        """
        logger.info(f"[In-App] {notification_type} to {user.username}: {title}")

        # В будущем здесь можно создать запись в модель Notification
        return {
            "status": "success",
            "type": notification_type,
            "title": title,
            "message": message,
            "data": data or {}
        }

    @staticmethod
    async def send_email(
        user: User,
        subject: str,
        message: str,
        html_message: Optional[str] = None
    ):
        """
        Асинхронная отправка email.
        """
        logger.info(f"[Email] Would send to {user.email}: {subject}")
        # TODO: В будущем подключить Celery + send_mail
        return True

    @staticmethod
    def bulk_toast(request, notifications: List[Dict]):
        """
        Отправить несколько toast-уведомлений сразу.
        """
        for n in notifications:
            NotificationService.send_toast(
                request,
                message=n.get("message", ""),
                level=n.get("level", "info")
            )

    @staticmethod
    def send_system(
        user: User,
        message: str,
        level: str = "info"
    ):
        """
        Системное уведомление (обновление, техническая информация и т.д.).
        """
        logger.info(f"[System] {level.upper()} for user {user.username}: {message}")
        # Можно сохранить в отдельную модель SystemNotification


# ==================== Удобная фабрика ====================

def get_notification_service():
    """Фабрика для удобного получения сервиса (и тестирования)"""
    return NotificationService()