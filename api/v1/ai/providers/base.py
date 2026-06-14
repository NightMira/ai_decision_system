# api/v1/ai/providers/base.py
"""
Абстрактный базовый класс для всех AI-провайдеров.

Назначение:
- Определяет единый интерфейс (контракт) для работы с языковыми моделями.
- Позволяет легко добавлять новые провайдеры (OpenAI, DeepSeek, GigaChat, Yandex Alice и т.д.).
- Обеспечивает единообразие API между разными моделями.

Используется:
- В ai/services.py
- В generators/response_generator.py и title_generator.py
- Во всех оркестраторах и views.

Принцип: Dependency Inversion Principle.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple


class AIClient(ABC):
    """Абстрактный клиент для всех AI-провайдеров"""

    @abstractmethod
    async def generate_response(
        self,
        prompt: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> Tuple[str, float]:
        """
        Генерация ответа от модели.

        Returns:
            Tuple[str, float]: (текст ответа, время генерации в секундах)
        """
        pass

    @abstractmethod
    async def generate_title(
        self,
        prompt: str,
        first_answer: str,
        max_length: int = 60
    ) -> str:
        """
        Генерация короткого названия чата.
        """
        pass

    @abstractmethod
    def get_model_name(self) -> str:
        """Возвращает имя текущей используемой модели"""
        pass