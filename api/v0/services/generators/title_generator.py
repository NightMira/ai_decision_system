# api/v1/services/generators/title_generator.py
"""
Сервис генерации названий чатов.
Отвечает исключительно за создание коротких, понятных заголовков.
"""

from typing import Optional
import logging

from api.v0.services.base import AIClient

logger = logging.getLogger(__name__)


class TitleGenerator:
    """
    Генератор названий чатов.
    Использует AIClient для создания осмысленных заголовков.
    """

    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client

    async def generate_title(
        self,
        prompt: str,
        first_answer: str,
        max_length: int = 60
    ) -> str:
        """
        Генерирует короткое и информативное название чата.
        
        Args:
            prompt: Первый запрос пользователя
            first_answer: Первый ответ модели
            max_length: Максимальная длина названия
            
        Returns:
            str: Сгенерированное название чата
        """
        try:
            title_prompt = f"""
            Создай короткое (3–7 слов), ёмкое и естественное название чата на русском языке.

            Первый запрос пользователя: "{prompt}"
            Первый ответ модели: "{first_answer[:350]}..."

            Требования к названию:
            - Максимум {max_length} символов
            - Без кавычек и специальных символов
            - Должно отражать суть разговора
            - Начинайся с заглавной буквы
            """

            # Используем AIClient для генерации
            title, _ = await self.ai_client.generate_response(
                prompt=title_prompt.strip(),
                system_prompt="Ты — помощник, который создаёт короткие и точные названия чатов.",
                temperature=0.7,
                num_predict=80
            )

            # Очистка результата
            title = title.strip().strip('"').strip("'").strip()
            
            # Если модель вернула слишком длинный или пустой заголовок — fallback
            if not title or len(title) > max_length or len(title) < 3:
                title = self._fallback_title(prompt)

            return title[:max_length]

        except Exception as e:
            logger.warning(f"Title generation failed: {e}")
            return self._fallback_title(prompt)

    def _fallback_title(self, prompt: str) -> str:
        """Резервный вариант названия, если AI не смог сгенерировать"""
        if len(prompt) <= 50:
            return prompt
        return prompt[:47] + "..."


# ==================== Удобная фабрика ====================

def get_title_generator() -> TitleGenerator:
    """Возвращает готовый генератор названий"""
    from api.v0.services.providers import OllamaClient
    
    ai_client = OllamaClient()
    return TitleGenerator(ai_client=ai_client)