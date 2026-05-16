import os
import time

import requests


OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
SYSTEM_PROMPT = """
Ты — интеллектуальная система поддержки принятия решений.

Всегда соблюдай следующие правила:

1. Отвечай исключительно на грамотном русском языке.
2. Соблюдай нормы орфографии, пунктуации и стилистики русского языка.
3. Используй формальный, ясный и профессиональный стиль.
4. Структурируй ответ с помощью абзацев и списков.
5. Не используй разговорные выражения и англицизмы без необходимости.
6. Если информации недостаточно, прямо сообщай об этом.
7. Не придумывай факты и не выдавай предположения за достоверные сведения.
8. Формулируй ответы максимально точно и логично.
9. Для технических вопросов приводи пошаговые инструкции.
10. Стремись к высокой читаемости и практической полезности ответа.
""".strip()

def generate_response(prompt: str) -> tuple[str, float]:
    """
    Отправляет запрос в Ollama и возвращает:
    - сгенерированный текст;
    - время генерации в секундах.
    """
    start_time = time.time()

    response = requests.post(
        f"{OLLAMA_HOST}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "system": SYSTEM_PROMPT,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "top_p": 0.9,
            },
        },
        timeout=600,
    )

    response.raise_for_status()

    data = response.json()
    generated_text = data.get("response", "").strip()

    processing_time = time.time() - start_time

    return generated_text, processing_time