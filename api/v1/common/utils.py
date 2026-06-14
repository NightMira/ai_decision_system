# api/v1/common/utils.py
"""
Вспомогательные утилиты API v1.

Назначение:
- Общие функции, которые используются в нескольких модулях.
- Получение CSRF-токена, обработка IP, очистка данных и т.д.

Используется:
- В views, services и middleware.
"""

import logging
from typing import Optional

from django.http import HttpRequest

logger = logging.getLogger(__name__)


def get_client_ip(request: HttpRequest) -> str:
    """Получение реального IP клиента с учётом прокси"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def get_csrf_token(request: HttpRequest) -> Optional[str]:
    """Безопасное получение CSRF-токена"""
    return request.META.get('CSRF_COOKIE') or request.COOKIES.get('csrftoken')


def truncate_text(text: str, max_length: int = 120) -> str:
    """Обрезает текст с добавлением ..."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def sanitize_prompt(prompt: str) -> str:
    """Базовая очистка промпта"""
    if not prompt:
        return ""
    return prompt.strip()[:10000]