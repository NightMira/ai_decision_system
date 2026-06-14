# api/v1/common/constants.py
"""
Глобальные константы для API v1.

Назначение:
- Централизованное хранение всех важных констант проекта.
- Упрощение поддержки и изменения параметров.

Используется:
- Во всех модулях API (views, serializers, services, throttling и т.д.)
"""

# Пагинация
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# AI
AI_DEFAULT_MODEL = "qwen2.5:3b"
AI_MAX_CONTEXT_MESSAGES = 14
AI_DEFAULT_TEMPERATURE = 0.7

# JWT / Auth
AUTH_COOKIE_NAME = "access_token"
REFRESH_COOKIE_NAME = "refresh_token"

# Rate Limiting
RATE_BURST = "60/min"
RATE_SUSTAINED = "300/hour"
RATE_AI_MESSAGE = "20/hour"

# Длина полей
MAX_CHAT_TITLE_LENGTH = 120
MAX_PROMPT_LENGTH = 10000
MAX_FEEDBACK_SUBJECT_LENGTH = 255