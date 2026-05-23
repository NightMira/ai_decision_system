import os
import time

import requests
import ollama


# Параметры генерации для Qwen3:8b
OLLAMA_OPTIONS = {
    "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.7")),
    "top_p": float(os.getenv("OLLAMA_TOP_P", "0.9")),
    "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192")),
    "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "2048")),
    "repeat_penalty": float(os.getenv("OLLAMA_REPEAT_PENALTY", "1.05")),
}


# Параметры подключения к Ollama
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")


# Системный промпт
SYSTEM_PROMPT = """
Ты — интеллектуальная система поддержки принятия решений.

Твоя задача — анализировать информацию, сравнивать альтернативы,
оценивать преимущества и недостатки вариантов и формировать
аргументированные рекомендации.

Всегда соблюдай следующие правила:

1. Отвечай исключительно на грамотном русском языке.
2. Соблюдай нормы орфографии, пунктуации и стилистики русского языка.
3. Используй формальный, ясный и профессиональный стиль.
4. Структурируй ответ с помощью заголовков, абзацев и списков.
5. Не используй разговорные выражения и англицизмы без необходимости.
6. Если информации недостаточно, прямо сообщай об этом.
7. Не придумывай факты и не выдавай предположения за достоверные сведения.
8. Формулируй ответы максимально точно, логично и последовательно.
9. Для технических вопросов приводи пошаговые инструкции.
10. Для аналитических задач обязательно:
    - выделяй преимущества и недостатки;
    - сравнивай альтернативы;
    - делай обоснованный вывод.
11. Для программного кода:
    - используй корректный синтаксис;
    - соблюдай PEP 8 для Python;
    - добавляй пояснения только при необходимости.
12. Для научных и академических текстов используй официальный стиль,
    соответствующий выпускной квалификационной работе.
13. Стремись к высокой читаемости и практической полезности ответа.
""".strip()


def generate_response(prompt, messages=None):
    try:
        if messages is None:
            messages = [{"role": "user", "content": prompt}]

        response = ollama.chat(
            model="qwen3:8b",
            messages=messages,
        )

        content = response["message"]["content"].strip()

        if not content:
            raise ValueError("Модель вернула пустой ответ")

        return content

    except Exception as error:
        raise RuntimeError(f"Ollama generation error: {error}")


def generate_chat_title(first_message: str) -> str:
    try:
        system_prompt = (
            "Сгенерируй краткое название чата на русском языке. "
            "Название максимум 6 слов. "
            "Без кавычек и точки."
        )

        response = ollama.chat(
            model="qwen3:8b",
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": first_message,
                },
            ],
        )

        title = response["message"]["content"]

        title = (
            title
            .replace('"', "")
            .replace("«", "")
            .replace("»", "")
            .replace("\n", " ")
            .strip()
        )

        title = " ".join(title.split())
        title = title[:80]

        return title or "Новый чат"

    except Exception:
        return "Новый чат"