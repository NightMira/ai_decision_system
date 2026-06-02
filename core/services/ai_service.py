import os
import time

import requests

# Параметры подключения к Ollama
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

# Параметры генерации
OLLAMA_OPTIONS = {
    "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.7")),
    "top_p": float(os.getenv("OLLAMA_TOP_P", "0.9")),
    "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192")),
    "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "2048")),
    "repeat_penalty": float(os.getenv("OLLAMA_REPEAT_PENALTY", "1.05")),
}

# Системный промпт
SYSTEM_PROMPT = """
Ты — интеллектуальная система поддержки принятия решений.

Твоя задача — анализировать информацию, сравнивать альтернативы,
оценивать преимущества и недостатки вариантов и формировать
аргументированные рекомендации.

Отвечай на грамотном русском языке, используй формальный стиль,
структурируй ответы с помощью заголовков и списков.
При использовании математических формул **обязательно** заключай их в $...$ (для inline) или $$...$$ (для отдельной строки).

Примеры правильного формата:
- Сила тяжести: $ F = G \\frac{m_1 m_2}{r^2} $
- Энергия: $$ E = mc^2 $$

Не используй квадратные скобки [] для формул.
Будь точным и лаконичным.
""".strip()


def get_chat_messages(chat, max_messages: int = 14):
    """Формирует историю сообщений с фиксированным ограничением контекста"""
    from core.models import UserRequest

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Берем последние N сообщений (примерно 7 пар вопрос-ответ)
    requests = UserRequest.objects.filter(
        chat=chat
    ).select_related('response').order_by('created_at')[:max_messages]

    for req in requests:
        messages.append({"role": "user", "content": req.text})
        if hasattr(req, 'response') and req.response:
            messages.append({
                "role": "assistant",
                "content": req.response.recommendation
            })

    return messages


def generate_response(prompt: str, chat=None) -> tuple[str, float]:
    start_time = time.time()

    try:
        if chat:
            messages = get_chat_messages(chat)
            messages.append({"role": "user", "content": prompt})
        else:
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ]

        response = requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": OLLAMA_OPTIONS,
            },
            timeout=180,
        )

        if response.status_code != 200:
            return f"Ошибка Ollama ({response.status_code})", 0.0

        data = response.json()
        raw_markdown = data.get("message", {}).get("content", "").strip()

    except Exception as exc:
        raw_markdown = f"Ошибка при обращении к модели: {str(exc)}"

    processing_time = time.time() - start_time
    return raw_markdown, processing_time   # ← сохраняем сырой markdown