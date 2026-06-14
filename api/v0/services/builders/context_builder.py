# api/v1/services/builders/context_builder.py
"""
Сервис для формирования контекста сообщений.
Отвечает за подготовку истории чата для отправки в AI модель.
Соблюдает Single Responsibility Principle.
"""

from typing import List, Dict, Optional
from asgiref.sync import sync_to_async
from core.models import Chat, UserRequest


class ContextBuilder:
    """
    Класс для построения контекста сообщений.
    Поддерживает ограничение по количеству сообщений и токенам.
    """

    def __init__(self, max_messages: int = 14, max_tokens: Optional[int] = None):
        self.max_messages = max_messages
        self.max_tokens = max_tokens  # Можно реализовать позже

    def build_context_sync(
        self,
        chat: Chat,
        system_prompt: str = None,
        current_prompt: str = None
    ) -> List[Dict[str, str]]:
        """
        Синхронная версия формирования контекста.
        """
        messages = []

        # 1. Системный промпт
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # 2. История сообщений чата
        history = self._get_chat_history_sync(chat)
        messages.extend(history)

        # 3. Текущее сообщение пользователя (если есть)
        if current_prompt:
            messages.append({"role": "user", "content": current_prompt})

        return messages

    async def build_context(
        self,
        chat: Chat,
        system_prompt: str = None,
        current_prompt: str = None
    ) -> List[Dict[str, str]]:
        """
        Асинхронная версия формирования контекста.
        """
        return await sync_to_async(self.build_context_sync)(
            chat, system_prompt, current_prompt
        )

    def _get_chat_history_sync(self, chat: Chat) -> List[Dict[str, str]]:
        """
        Синхронная версия получения истории сообщений.
        """
        # Берем последние N запросов
        user_requests = UserRequest.objects.filter(
            chat=chat
        ).select_related('response').order_by('created_at')[:self.max_messages]

        history = []

        for req in user_requests:
            # Сообщение пользователя
            history.append({
                "role": "user",
                "content": req.text
            })

            # Ответ модели (если есть)
            if hasattr(req, 'response') and req.response:
                history.append({
                    "role": "assistant",
                    "content": req.response.recommendation
                })

        return history

    async def _get_chat_history(self, chat: Chat) -> List[Dict[str, str]]:
        """
        Асинхронная версия получения истории сообщений.
        """
        return await sync_to_async(self._get_chat_history_sync)(chat)

    def get_last_n_messages_sync(self, chat: Chat, n: int = 10) -> List[Dict[str, str]]:
        """
        Синхронная версия получения последних N сообщений.
        """
        user_requests = UserRequest.objects.filter(
            chat=chat
        ).select_related('response').order_by('-created_at')[:n]

        messages = []
        for req in reversed(user_requests):  # от старых к новым
            messages.append({
                "id": req.id,
                "role": "user",
                "content": req.text,
                "created_at": req.created_at
            })
            if hasattr(req, 'response') and req.response:
                messages.append({
                    "id": req.response.id,
                    "role": "assistant",
                    "content": req.response.recommendation,
                    "processing_time": req.response.processing_time,
                    "created_at": req.response.created_at
                })

        return messages

    async def get_last_n_messages(self, chat: Chat, n: int = 10) -> List[Dict[str, str]]:
        """
        Асинхронная версия получения последних N сообщений.
        """
        return await sync_to_async(self.get_last_n_messages_sync)(chat, n)