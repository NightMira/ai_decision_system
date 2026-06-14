# core/views/notifications_views.py
"""
Централизованная система уведомлений проекта.

Поддерживает два типа:
1. Внутристраничные (Toast) — success, error, warning, info
2. Браузерные уведомления (Notification API) — для важных событий
"""

from django.contrib import messages
from django.http import JsonResponse
from api.v0.authentication import login_required_jwt


# ==================== ВНУТРИСТРАНИЧНЫЕ УВЕДОМЛЕНИЯ (Toast) ====================

def show_toast(request, message, level="success"):
    """
    Добавляет toast-уведомление через Django messages.
    Используется в views.
    """
    levels = {
        "success": messages.SUCCESS,
        "error": messages.ERROR,
        "warning": messages.WARNING,
        "info": messages.INFO,
    }
    messages.add_message(request, levels.get(level, messages.INFO), message)


def show_toast_success(request, message):
    show_toast(request, message, "success")


def show_toast_error(request, message):
    show_toast(request, message, "error")


def show_toast_warning(request, message):
    show_toast(request, message, "warning")


def show_toast_info(request, message):
    show_toast(request, message, "info")


# ==================== БРАУЗЕРНЫЕ УВЕДОМЛЕНИЯ (Notification API) ====================

@login_required_jwt
def send_browser_notification(request, title, body, url=None, tag=None):
    """
    Подготавливает данные для браузерного уведомления.
    Frontend (JS) будет показывать Notification API.
    """
    data = {
        "status": "success",
        "notification": {
            "title": title,
            "body": body,
            "url": url or "/",
            "tag": tag or "mirgame-notification",
            "icon": "/static/img/logo.png"  # можно изменить
        }
    }
    return JsonResponse(data)


# Примеры использования:
def notify_message_ready(request, chat_title):
    """Пример: уведомление о готовности ответа модели"""
    return send_browser_notification(
        request,
        title="Ответ готов",
        body=f"В чате «{chat_title}» появился новый ответ",
        url=f"/?chat={request.GET.get('chat')}",
        tag="message-ready"
    )


def notify_system_message(request, message):
    """Системное уведомление"""
    return send_browser_notification(
        request,
        title="MirGame AI DSS",
        body=message,
        tag="system"
    )