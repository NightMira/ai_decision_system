# api/v1/ai/services.py
"""
AI Services — основной сервисный слой модуля AI.

Назначение:
- Предоставляет удобный доступ к AI-клиенту.
- Содержит высокоуровневые сервисы для работы с генерацией (в будущем).
- Централизует инициализацию провайдеров.

Используется:
- В ai/views.py
- В chats/ модуле (для генерации ответов)

Не содержит:
- Оркестрацию сообщений (это будет в chats/services.py)
- Репозитории
- Прямые HTTP-запросы (это в providers/)
"""

import logging
from typing import Type

from api.v1.ai.providers.base import AIClient
from api.v1.ai.providers.ollama import OllamaClient

logger = logging.getLogger(__name__)


# Глобальный AI клиент (по умолчанию — Ollama)
ai_client: AIClient = OllamaClient()


def get_ai_client() -> AIClient:
    """Возвращает текущий AI клиент.
    Позволяет легко подменять провайдера в тестах или при расширении."""
    return ai_client


def set_ai_client(client_class: Type[AIClient]):
    """Смена AI провайдера (для тестирования или multi-provider)"""
    global ai_client
    ai_client = client_class()
    logger.info(f"AI client switched to {client_class.__name__}")


# В будущем здесь можно добавить:
# - ResponseGenerator
# - TitleGenerator
# - ContextBuilder (высокого уровня)