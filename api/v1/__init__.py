# api/v1/__init__.py
"""
API v1 — основной слой REST API проекта MirGame AI DSS.

Это единственный источник правды для всех клиентов:
- Веб-интерфейс (PWA)
- Мобильные приложения
- Внешние интеграции

Структура:
- auth/        → Аутентификация и токены
- users/       → Профиль и настройки пользователя
- chats/       → Управление чатами
- ai/          → Генерация ответов от моделей
- billing/     → Тарифы и платежи (будет добавлено)
- common/      → Общие компоненты (responses, utils и т.д.)

Все views используют сервисный слой и репозитории.
"""

# Версия API
__version__ = "1.0.0"

# Основные экспорты для удобства импорта
from api.v1.exceptions import custom_exception_handler
from api.v1.authentication import (
    JWTAuthenticationFromHeader,
    JWTAuthenticationFromCookie,
)

__all__ = [
    'custom_exception_handler',
    'JWTAuthenticationFromHeader',
    'JWTAuthenticationFromCookie',
]