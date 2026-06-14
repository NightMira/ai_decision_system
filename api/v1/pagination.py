# api/v1/pagination.py
"""
Кастомная пагинация для API v1.

Назначение:
- Унифицированная пагинация для всех списковых эндпоинтов.
- Поддержка больших чатов и истории сообщений.
- Настраиваемые параметры размера страницы.

Используется:
- В ChatListView, MessageListView и других list-эндпоинтах.
- Для контроля нагрузки на клиент и сервер.

Не содержит:
- Бизнес-логику фильтрации.
- Специфичную логику конкретных моделей.

Зависимости:
- rest_framework.pagination
"""

from rest_framework.pagination import PageNumberPagination


class StandardResultsSetPagination(PageNumberPagination):
    """
    Стандартная пагинация для большинства эндпоинтов.
    """
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class ChatMessagesPagination(PageNumberPagination):
    """
    Специализированная пагинация для сообщений в чате.
    Позволяет загружать больше сообщений за раз.
    """
    page_size = 30
    page_size_query_param = 'page_size'
    max_page_size = 200


class ChatListPagination(PageNumberPagination):
    """
    Пагинация для списка чатов пользователя.
    """
    page_size = 15
    page_size_query_param = 'page_size'
    max_page_size = 50