# api/v1/common/responses.py
"""
Унифицированные ответы API v1.

Назначение:
- Стандартизация всех успешных и ошибочных ответов.
- Единый формат для всех клиентов (PWA, мобильные приложения, внешние интеграции).

Используется:
- Во всех views и сервисах.
"""

from rest_framework.response import Response
from rest_framework import status


class APIResponse:
    """Класс для создания стандартизированных ответов API"""

    @staticmethod
    def success(data=None, message: str = None, status_code: int = status.HTTP_200_OK):
        """Успешный ответ"""
        response = {
            "status": "success",
        }
        if message:
            response["message"] = message
        if data is not None:
            response["data"] = data

        return Response(response, status=status_code)

    @staticmethod
    def error(message: str, code: int = status.HTTP_400_BAD_REQUEST, errors=None):
        """Ошибка"""
        response = {
            "status": "error",
            "message": message,
        }
        if errors:
            response["errors"] = errors

        return Response(response, status=code)

    @staticmethod
    def created(data=None, message: str = "Resource created successfully"):
        """Успешное создание ресурса (201)"""
        return APIResponse.success(data, message, status.HTTP_201_CREATED)

    @staticmethod
    def no_content(message: str = "No content"):
        """Нет содержимого (204)"""
        return Response({"status": "success", "message": message}, status=status.HTTP_204_NO_CONTENT)