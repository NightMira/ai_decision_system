# api/v1/throttling.py
"""
Система ограничения частоты запросов (Throttling) для API v1.

Назначение:
- Защита от滥用 (abuse) и DDoS-атак.
- Ограничение нагрузки на Ollama и PostgreSQL.
- Разные лимиты для анонимных, обычных и премиум пользователей.

Используется:
- Во всех views через DEFAULT_THROTTLE_CLASSES в settings.py.
- Особенно критично для AI-генерации (/ai/ и /chats/.../messages/).

Не содержит:
- Бизнес-логику.
- Проверку подписок (это в permissions).

Зависимости:
- rest_framework.throttling
"""

from rest_framework.throttling import SimpleRateThrottle


class BurstRateThrottle(SimpleRateThrottle):
    """
    Короткие всплески запросов (burst).
    Защита от быстрого флуда.
    """
    scope = 'burst'
    rate = '60/min'  # 60 запросов в минуту


class SustainedRateThrottle(SimpleRateThrottle):
    """
    Долгосрочное ограничение.
    Основной лимит для обычных пользователей.
    """
    scope = 'sustained'
    rate = '300/hour'  # ~5 запросов в минуту в среднем


class AIMessageThrottle(SimpleRateThrottle):
    """
    Специальный лимит на генерацию ответов от AI.
    Самый строгий — чтобы не перегружать Ollama.
    """
    scope = 'ai_message'
    rate = '20/hour'   # Можно будет повысить для Premium


class UserListThrottle(SimpleRateThrottle):
    """Лимит на просмотр списков (чаты, сообщения)"""
    scope = 'user_list'
    rate = '120/min'