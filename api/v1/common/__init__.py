# api/v1/common/__init__.py
"""
Общие компоненты API v1.

Содержит:
- Унифицированные ответы
- Константы
- Вспомогательные утилиты

Это общий модуль, который используется всеми подмодулями (auth, chats, ai, users и т.д.).
"""

from api.v1.common.responses import APIResponse
from api.v1.common.constants import (
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    AI_DEFAULT_MODEL,
)

__all__ = [
    'APIResponse',
    'DEFAULT_PAGE_SIZE',
    'MAX_PAGE_SIZE',
    'AI_DEFAULT_MODEL',
]