# api/v1/ai/providers/ollama.py
"""
Реализация AI клиента для Ollama (локальная модель).

Назначение:
- Подключение к локальному Ollama серверу.
- Поддержка /api/chat и /api/generate.
- Асинхронная работа с httpx.
- Обработка типичных ошибок (таймаут, модель не загружена и т.д.).

Используется:
- Через base.AIClient в сервисном слое.
"""

import os
import time
import logging
from typing import List, Dict, Optional, Tuple

import httpx

from api.v1.ai.providers import AIClient
from api.v1.ai.exceptions import (
    AIGenerationError,
    ModelNotAvailableError,
    ProviderConnectionError,
)

logger = logging.getLogger(__name__)


class OllamaClient(AIClient):
    """Клиент для работы с Ollama"""

    def __init__(self):
        self.host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        self.model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

        self.default_options = {
            "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.7")),
            "top_p": float(os.getenv("OLLAMA_TOP_P", "0.9")),
            "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192")),
            "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "2048")),
            "repeat_penalty": float(os.getenv("OLLAMA_REPEAT_PENALTY", "1.05")),
        }
        self.timeout = float(os.getenv("OLLAMA_TIMEOUT", "180.0"))

    async def generate_response(
        self,
        prompt: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> Tuple[str, float]:
        """Генерация ответа через Ollama /api/chat"""
        start_time = time.time()

        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            if chat_history:
                messages.extend(chat_history)
            messages.append({"role": "user", "content": prompt})

            options = {**self.default_options, **kwargs}

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.host}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": False,
                        "options": options,
                    }
                )

                if response.status_code != 200:
                    error_text = response.text[:300]
                    logger.error(f"Ollama error {response.status_code}: {error_text}")
                    if "model requires more system memory" in error_text:
                        raise ModelNotAvailableError("Модель требует больше памяти")
                    raise AIGenerationError(f"Ollama returned status {response.status_code}")

                data = response.json()
                content = data.get("message", {}).get("content", "").strip()

                processing_time = time.time() - start_time
                logger.info(f"Ollama response generated in {processing_time:.2f}s")

                return content, processing_time

        except httpx.TimeoutException:
            logger.error("Ollama request timeout")
            raise AIGenerationError("Превышено время ожидания ответа от модели")
        except httpx.ConnectError:
            logger.error("Cannot connect to Ollama")
            raise ProviderConnectionError("Не удалось подключиться к Ollama. Убедитесь, что сервер запущен.")
        except Exception as e:
            logger.exception("Unexpected error in OllamaClient")
            raise AIGenerationError(f"Ошибка при обращении к модели: {str(e)}")

    async def generate_title(
        self,
        prompt: str,
        first_answer: str,
        max_length: int = 60
    ) -> str:
        """Генерация названия чата"""
        try:
            title_prompt = f"""
            Создай короткое (3–7 слов), ёмкое и естественное название чата на русском языке.

            Первый запрос: "{prompt}"
            Первый ответ: "{first_answer[:350]}..."

            Требования: максимум {max_length} символов, без кавычек, начинается с заглавной буквы.
            """

            async with httpx.AsyncClient(timeout=25.0) as client:
                response = await client.post(
                    f"{self.host}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": title_prompt.strip(),
                        "stream": False,
                        "options": {"temperature": 0.7, "num_predict": 80, "top_p": 0.9}
                    }
                )

                if response.status_code == 200:
                    title = response.json().get("response", "").strip()
                    title = title.strip('"').strip("'").strip()
                    if title and 3 < len(title) <= max_length:
                        return title

        except Exception as e:
            logger.warning(f"Title generation failed: {e}")

        # Fallback
        return (prompt[:max_length-3] + "...") if len(prompt) > max_length else prompt

    def get_model_name(self) -> str:
        return self.model