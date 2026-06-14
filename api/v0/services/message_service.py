# api/v1/services/message_service.py
"""
Высокоуровневый сервис для работы с сообщениями.
Оркестрирует создание, редактирование, перегенерацию и обратную связь.
"""

from typing import Tuple, Optional, Dict, List
import logging

from django.contrib.auth.models import User
from core.models import Chat, UserRequest, Response

from api.v0.services.generators.response_generator import ResponseGenerator
from api.v0.services.feedback_service import FeedbackService

logger = logging.getLogger(__name__)


class MessageService:
    """
    Сервис для управления сообщениями в чатах.
    """

    def __init__(self):
        self.response_generator = ResponseGenerator()
        self.feedback_service = FeedbackService()

    async def send_message(
        self,
        user: User,
        chat: Chat,
        prompt: str
    ) -> Tuple[UserRequest, Response]:
        """
        Отправить новое сообщение и получить ответ от модели.
        """
        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        # Создаём запрос пользователя
        user_request = UserRequest.objects.create(
            user=user,
            chat=chat,
            text=prompt.strip(),
            status="PROCESSING"
        )

        try:
            # Генерируем ответ
            answer, processing_time = await self.response_generator.generate(
                prompt=prompt,
                chat=chat
            )

            # Сохраняем ответ модели
            response_obj = Response.objects.create(
                request=user_request,
                recommendation=answer,
                processing_time=processing_time,
                model_name="qwen2.5:3b"
            )

            user_request.status = "COMPLETED"
            user_request.save(update_fields=["status", "updated_at"])

            logger.info(f"Message sent in chat {chat.id} by user {user.username}")

            return user_request, response_obj

        except Exception as e:
            user_request.status = "ERROR"
            user_request.save(update_fields=["status"])
            logger.error(f"Failed to send message in chat {chat.id}: {e}")
            raise

    async def edit_message(
        self,
        user: User,
        message_id: int,
        new_prompt: str
    ) -> Tuple[UserRequest, Response]:
        """
        Редактировать сообщение пользователя + перегенерировать ответ модели.
        """
        user_request = UserRequest.objects.select_related('chat', 'response').get(
            id=message_id, 
            user=user
        )

        # Обновляем текст запроса
        user_request.text = new_prompt.strip()
        user_request.status = "PROCESSING"
        user_request.save()

        try:
            # Перегенерируем ответ
            answer, processing_time = await self.response_generator.generate(
                prompt=new_prompt,
                chat=user_request.chat
            )

            if hasattr(user_request, 'response') and user_request.response:
                # Обновляем существующий ответ
                user_request.response.recommendation = answer
                user_request.response.processing_time = processing_time
                user_request.response.save()
                response_obj = user_request.response
            else:
                response_obj = Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=processing_time,
                    model_name="qwen2.5:3b"
                )

            user_request.status = "COMPLETED"
            user_request.save(update_fields=["status"])

            logger.info(f"Message {message_id} edited by user {user.username}")

            return user_request, response_obj

        except Exception as e:
            user_request.status = "ERROR"
            user_request.save(update_fields=["status"])
            logger.error(f"Failed to edit message {message_id}: {e}")
            raise

    async def regenerate_message(
        self,
        user: User,
        message_id: int
    ) -> Response:
        """
        Перегенерировать ответ модели на существующее сообщение пользователя.
        """
        user_request = UserRequest.objects.select_related('chat', 'response').get(
            id=message_id, 
            user=user
        )

        try:
            answer, processing_time = await self.response_generator.generate(
                prompt=user_request.text,
                chat=user_request.chat
            )

            if hasattr(user_request, 'response') and user_request.response:
                user_request.response.recommendation = answer
                user_request.response.processing_time = processing_time
                user_request.response.save()
                return user_request.response
            else:
                return Response.objects.create(
                    request=user_request,
                    recommendation=answer,
                    processing_time=processing_time,
                    model_name="qwen2.5:3b"
                )

        except Exception as e:
            logger.error(f"Failed to regenerate message {message_id}: {e}")
            raise

    async def add_feedback(
        self,
        user: User,
        message_id: int,
        feedback_type: str,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Добавить лайк / дизлайк к сообщению.
        """
        if feedback_type not in ['like', 'dislike']:
            raise ValueError("Feedback type must be 'like' or 'dislike'")

        return await self.feedback_service.like_message(user, message_id) if feedback_type == 'like' \
            else await self.feedback_service.dislike_message(user, message_id, reason=reason)


# ==================== Удобная фабрика ====================

def get_message_service() -> MessageService:
    """Возвращает готовый сервис сообщений"""
    return MessageService()