# api/v1/ai/providers/__init__.py
"""
Провайдеры AI моделей для модуля api/v1/ai.

Назначение:
- Экспорт всех доступных AI клиентов.
- Централизованное место для импорта провайдеров.

Текущие провайдеры:
- Ollama (локальный)
- В будущем: OpenAI, DeepSeek, GigaChat и др.
"""

from api.v1.ai.providers.base import AIClient
from api.v1.ai.providers.ollama import OllamaClient

__all__ = [
    'AIClient',
    'OllamaClient',
]

# Удобный дефолтный клиент
default_client = OllamaClient