# api/v1/ai/exceptions.py
"""
Исключения специфичные для AI-модуля.

Назначение:
- Чёткое разделение ошибок связанных с генерацией ответов.
- Улучшенная обработка и логирование ошибок Ollama / других моделей.
- Возможность отличать ошибки сети, лимитов контекста и проблем с моделью.

Используется:
- В ai/views.py
- В ai/services/ и providers/
- В MessageOrchestrator
"""

from api.v1.exceptions import APIException


class AIGenerationError(APIException):
    """Базовая ошибка генерации ответа AI"""
    pass


class ModelNotAvailableError(AIGenerationError):
    """Модель не загружена или недоступна (Ollama)"""
    pass


class ContextLimitExceededError(AIGenerationError):
    """Превышен лимит контекста модели"""
    pass


class ProviderConnectionError(AIGenerationError):
    """Ошибка подключения к провайдеру (Ollama сервер не запущен и т.д.)"""
    pass


class InvalidPromptError(AIGenerationError):
    """Некорректный или пустой промпт"""
    pass


class RateLimitExceededError(AIGenerationError):
    """Превышен лимит запросов к AI (throttling)"""
    pass