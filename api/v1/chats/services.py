# api/v1/chats/services.py
"""
Сервисы для работы с чатами.

Назначение:
- Бизнес-логика управления чатами (создание, переименование, удаление).
- Интеграция с AI-модулем для генерации названий.

Используется:
- В chats/views.py
"""

import logging
from typing import Tuple, Optional
from django.db import transaction

from django.contrib.auth import get_user_model
from core.models import Chat, UserRequest, AIResponse

from api.v1.ai.services import get_ai_client

logger = logging.getLogger(__name__)

User = get_user_model()


class ChatService:
    """Сервис для управления чатами"""

    @staticmethod
    def create_chat(user, title: Optional[str] = None) -> Chat:
        """Создать новый чат"""
        if not title:
            title = "Новый чат"
        return Chat.objects.create(user=user, title=title)

    @staticmethod
    def rename_chat(chat: Chat, new_title: str) -> Chat:
        """Переименовать чат"""
        chat.title = new_title.strip()[:120]
        chat.save(update_fields=['title', 'updated_at'])
        return chat

    @staticmethod
    def delete_chat(chat: Chat) -> bool:
        """Удалить чат"""
        chat.delete()
        return True

    @staticmethod
    def toggle_pin(chat: Chat) -> bool:
        """Закрепить/открепить чат"""
        chat.is_pinned = not chat.is_pinned
        chat.save(update_fields=['is_pinned'])
        return chat.is_pinned

class MessageOrchestrator:
    """Главный оркестратор сообщений (критический приоритет)"""

    @staticmethod
    @transaction.atomic
    def send_message(user, chat_id: Optional[int], prompt: str):
        """Создаёт чат + сообщение + ответ модели в одной транзакции"""
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        # Получаем или создаём чат
        if chat_id:
            chat = Chat.objects.get(id=chat_id, user=user)
        else:
            chat = Chat.objects.create(user=user, title="Новый чат")

        # Создаём запрос пользователя
        user_request = UserRequest.objects.create(
            user=user,
            chat=chat,
            text=prompt.strip(),
            status="PROCESSING"
        )

        try:
            # Генерация ответа
            client = get_ai_client()
            answer, processing_time = client.generate_response(prompt=prompt)

            # Сохраняем ответ
            ai_response = AIResponse.objects.create(
                request=user_request,
                recommendation=answer,
                processing_time=processing_time,
                model_name=client.get_model_name()
            )

            user_request.status = "COMPLETED"
            user_request.save(update_fields=["status", "updated_at"])

            return user_request, ai_response, chat

        except Exception as e:
            user_request.status = "ERROR"
            user_request.save(update_fields=["status"])
            raise e
        
def get_chat_service():
    """Фабрика сервиса чатов"""
    return ChatService()

def get_message_orchestrator():
    return MessageOrchestrator()