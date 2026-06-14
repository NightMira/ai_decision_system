# api/v1/exceptions.py
"""
Custom exceptions and exception handler for API v1.

Назначение:
- Централизованные исключения для всего API.
- Единый формат ошибок для всех клиентов (веб, PWA, мобильные приложения).
- Кастомный обработчик исключений DRF.

Используется:
- Во всех views и сервисах API v1.
- Для унифицированной обработки ValidationError, NotFoundError и т.д.

Не содержит:
- Бизнес-логику (только исключения и их обработку).
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class APIException(Exception):
    """Базовое исключение для всего API v1"""
    pass


class ValidationError(APIException):
    """Ошибка валидации данных"""
    pass


class NotFoundError(APIException):
    """Ресурс не найден"""
    pass


class PermissionDeniedError(APIException):
    """Недостаточно прав"""
    pass


class ConflictError(APIException):
    """Конфликт состояния (например, уже существует)"""
    pass


class AuthenticationError(APIException):
    """Ошибка аутентификации"""
    pass


def custom_exception_handler(exc, context):
    """
    Кастомный обработчик исключений для DRF.
    Приводит все ошибки к единому формату ответа.
    """
    # Сначала вызываем стандартный обработчик DRF
    response = exception_handler(exc, context)

    if response is not None:
        # Приводим к единому формату
        response.data = {
            'status': 'error',
            'message': response.data.get('detail', str(exc)),
            'errors': response.data if isinstance(response.data, dict) and 'detail' not in response.data else None,
        }
    else:
        # Необработанные исключения
        response = Response({
            'status': 'error',
            'message': str(exc),
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    return response