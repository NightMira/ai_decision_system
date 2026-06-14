# api/v1/ai/__init__.py
"""
Подмодуль AI API v1.

Отвечает за всё, что связано с генерацией ответов от языковых моделей.

Содержит:
- Views для отправки сообщений и управления генерацией
- Сервисы для работы с разными провайдерами (Ollama, OpenAI и т.д.)
- Абстрактный базовый клиент AI
- Исключения специфичные для AI

Не содержит:
- HTML-логику
- Прямые вызовы моделей (всё через providers)
- Управление чатами (это в chats/)
"""

from api.v1.ai.exceptions import (
    AIGenerationError,
    ModelNotAvailableError,
    ContextLimitExceededError,
)

__all__ = [
    'AIGenerationError',
    'ModelNotAvailableError',
    'ContextLimitExceededError',
]