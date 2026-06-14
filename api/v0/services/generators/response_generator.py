# api/v1/services/generators/response_generator.py
"""
Сервис генерации ответов от AI модели.
Отвечает только за генерацию ответа, не занимается контекстом, названиями чатов и т.д.
"""

from typing import Tuple, Optional, Dict, List
import time
import logging

from api.v0.services.base.ai_client import AIClient
from api.v0.services.builders.context_builder import ContextBuilder

logger = logging.getLogger(__name__)


class ResponseGenerator:
    """
    Высокоуровневый сервис для генерации ответов.
    Использует AIClient и ContextBuilder.
    """

    def __init__(self, ai_client: AIClient, context_builder: Optional[ContextBuilder] = None):
        self.ai_client = ai_client
        self.context_builder = context_builder or ContextBuilder(max_messages=14)

    # api/v1/services/generators/response_generator.py

    async def generate(
        self,
        prompt: str,
        chat=None,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> Tuple[str, float]:
        """
        Основной метод генерации ответа.
        """
        start_time = time.time()

        try:
            # 1. Формируем контекст (ДОБАВИТЬ await)
            messages = await self.context_builder.build_context(
                chat=chat,
                system_prompt=system_prompt,
                current_prompt=prompt
            )

            # 2. Генерируем ответ через AI Client
            answer, processing_time = await self.ai_client.generate_response(
                prompt=prompt,
                chat_history=messages[:-1] if messages and messages[-1]["role"] == "user" else messages,
                system_prompt=system_prompt,
                **kwargs
            )

            total_time = time.time() - start_time
            logger.info(f"Response generated in {total_time:.2f}s | Model time: {processing_time:.2f}s")

            return answer, total_time

        except Exception as e:
            logger.error(f"Response generation failed: {e}", exc_info=True)
            total_time = time.time() - start_time
            return f"Ошибка генерации ответа: {str(e)}", total_time


# ==================== Удобные фабричные функции ====================

def get_response_generator() -> ResponseGenerator:
    """Возвращает готовый генератор ответов (singleton-like)"""
    from api.v0.services.providers import OllamaClient

    ai_client = OllamaClient()
    context_builder = ContextBuilder(max_messages=14)

    return ResponseGenerator(ai_client=ai_client, context_builder=context_builder)


# Для удобства импорта
default_generator = get_response_generator()