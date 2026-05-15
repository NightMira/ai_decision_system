import os
import time

import requests


OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")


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
            "prompt": prompt,
            "stream": False,
        },
        timeout=600,
    )

    response.raise_for_status()

    data = response.json()
    generated_text = data.get("response", "").strip()

    processing_time = time.time() - start_time

    return generated_text, processing_time