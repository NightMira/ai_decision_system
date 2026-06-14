# api/v1/services/base/ai_client.py
"""
Абстрактный клиент для AI моделей.
Определяет контракт для всех провайдеров.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple


class AIClient(ABC):
    """Абстрактный базовый класс для всех AI провайдеров"""
    
    @abstractmethod
    async def generate_response(
        self,
        prompt: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> Tuple[str, float]:
        """
        Генерация ответа от AI модели.
        
        Args:
            prompt: Текущий запрос пользователя
            chat_history: История диалога [{"role": "user/assistant", "content": "..."}]
            system_prompt: Системный промпт
            **kwargs: Дополнительные параметры (temperature, max_tokens и т.д.)
            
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
        Генерация названия чата.
        
        Args:
            prompt: Первый запрос пользователя
            first_answer: Первый ответ модели
            max_length: Максимальная длина названия
            
        Returns:
            str: Сгенерированное название
        """
        pass
    
    @abstractmethod
    def get_model_name(self) -> str:
        """Возвращает имя текущей модели"""
        pass