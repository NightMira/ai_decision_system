# api/v1/services/feedback_service.py
"""
Сервис обработки обратной связи (лайки, дизлайки, отчёты об ошибках).
Отвечает только за работу с фидбеком пользователей.
"""

from typing import Dict, Any, Optional, List
import logging

from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

from core.models import Feedback
from api.v0.services.exceptions import FeedbackError

logger = logging.getLogger(__name__)


class FeedbackService:
    """
    Сервис для работы с обратной связью пользователей.
    Single Responsibility: только управление фидбеком.
    """

    # Константы для типов фидбека
    FEEDBACK_TYPES = {
        'bug': '🐛 Баг',
        'feature': '💡 Предложение',
        'question': '❓ Вопрос',
        'other': '📝 Другое'
    }
    
    # Константы для реакций на сообщения
    REACTION_TYPES = ['like', 'dislike']

    @staticmethod
    async def create_feedback(
        user: User,
        feedback_type: str,
        subject: str,
        message: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Feedback:
        """
        Создаёт запись обратной связи от пользователя.

        Args:
            user: Пользователь, отправивший фидбек
            feedback_type: Тип фидбека (bug, feature, question, other)
            subject: Тема обращения
            message: Текст сообщения
            metadata: Дополнительные данные (браузер, страница и т.д.)

        Returns:
            Feedback: Созданный объект фидбека

        Raises:
            FeedbackError: Если не удалось создать фидбек
        """
        # Валидация типа фидбека
        valid_types = dict(Feedback.TYPE_CHOICES).keys()
        if feedback_type not in valid_types:
            logger.warning(f"Invalid feedback type: {feedback_type}, using 'other'")
            feedback_type = 'other'

        # Валидация данных
        if not subject or not subject.strip():
            raise FeedbackError("Subject cannot be empty")
        
        if not message or not message.strip():
            raise FeedbackError("Message cannot be empty")

        try:
            feedback = Feedback.objects.create(
                user=user,
                feedback_type=feedback_type,
                subject=subject.strip()[:255],
                message=message.strip(),
                metadata=metadata or {}
            )

            logger.info(
                f"Feedback created: type={feedback_type}, "
                f"user={user.username}, id={feedback.id}"
            )
            
            return feedback

        except Exception as e:
            logger.error(f"Failed to create feedback: {e}")
            raise FeedbackError(f"Could not create feedback: {str(e)}")

    @staticmethod
    async def like_message(
        user: User,
        message_id: int,
        chat_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Поставить лайк сообщению.

        Args:
            user: Пользователь, ставящий лайк
            message_id: ID сообщения
            chat_id: ID чата (опционально)

        Returns:
            Dict: Результат операции
        """
        try:
            # TODO: Реализовать сохранение лайка в отдельную модель
            # Пока заглушка — в будущем можно расширить модель MessageReaction
            
            logger.info(
                f"User {user.username} liked message {message_id} "
                f"(chat: {chat_id})"
            )
            
            return {
                "status": "success",
                "action": "like",
                "message_id": message_id,
                "chat_id": chat_id,
                "message": "Message liked successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to like message {message_id}: {e}")
            raise FeedbackError(f"Could not like message: {str(e)}")

    @staticmethod
    async def dislike_message(
        user: User,
        message_id: int,
        chat_id: Optional[int] = None,
        reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Поставить дизлайк сообщению с возможностью указать причину.

        Args:
            user: Пользователь, ставящий дизлайк
            message_id: ID сообщения
            chat_id: ID чата (опционально)
            reason: Причина дизлайка (опционально)

        Returns:
            Dict: Результат операции
        """
        try:
            # TODO: Реализовать сохранение дизлайка в отдельную модель
            
            logger.info(
                f"User {user.username} disliked message {message_id} "
                f"(chat: {chat_id}, reason: {reason})"
            )
            
            return {
                "status": "success",
                "action": "dislike",
                "message_id": message_id,
                "chat_id": chat_id,
                "reason": reason,
                "message": "Message disliked successfully"
            }
            
        except Exception as e:
            logger.error(f"Failed to dislike message {message_id}: {e}")
            raise FeedbackError(f"Could not dislike message: {str(e)}")

    @staticmethod
    async def get_user_feedback(
        user: User, 
        limit: int = 20,
        feedback_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Получить историю фидбека пользователя.

        Args:
            user: Пользователь
            limit: Максимальное количество записей
            feedback_type: Фильтр по типу фидбека

        Returns:
            List[Dict]: Список фидбеков в виде словарей
        """
        try:
            # Базовый запрос
            feedbacks = Feedback.objects.filter(user=user)
            
            # Фильтр по типу
            if feedback_type:
                feedbacks = feedbacks.filter(feedback_type=feedback_type)
            
            # Сортировка и лимит
            feedbacks = feedbacks.order_by('-created_at')[:limit]
            
            # Форматирование результата
            result = []
            for fb in feedbacks:
                result.append({
                    "id": fb.id,
                    "type": fb.feedback_type,
                    "subject": fb.subject,
                    "message": fb.message,
                    "metadata": fb.metadata,
                    "created_at": fb.created_at.isoformat() if fb.created_at else None,
                    "updated_at": fb.updated_at.isoformat() if fb.updated_at else None,
                })
            
            logger.debug(f"Retrieved {len(result)} feedback entries for user {user.username}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get user feedback: {e}")
            raise FeedbackError(f"Could not retrieve feedback: {str(e)}")

    @staticmethod
    async def get_feedback_stats(user: User) -> Dict[str, int]:
        """
        Получить статистику фидбека пользователя.

        Args:
            user: Пользователь

        Returns:
            Dict: Статистика по типам фидбека
        """
        try:
            stats = {}
            for fb_type, _ in Feedback.TYPE_CHOICES:
                count = Feedback.objects.filter(
                    user=user, 
                    feedback_type=fb_type
                ).count()
                stats[fb_type] = count
            
            stats['total'] = sum(stats.values())
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get feedback stats: {e}")
            return {'total': 0}

    @staticmethod
    async def delete_feedback(feedback_id: int, user: User) -> bool:
        """
        Удалить запись фидбека (только для владельца).

        Args:
            feedback_id: ID фидбека
            user: Пользователь (владелец)

        Returns:
            bool: True если удалён, False если не найден

        Raises:
            FeedbackError: Если пользователь не владелец
        """
        try:
            feedback = Feedback.objects.get(id=feedback_id)
            
            # Проверка прав
            if feedback.user != user:
                raise FeedbackError("You can only delete your own feedback")
            
            feedback.delete()
            logger.info(f"User {user.username} deleted feedback {feedback_id}")
            
            return True
            
        except ObjectDoesNotExist:
            logger.warning(f"Feedback {feedback_id} not found")
            return False
        except Exception as e:
            logger.error(f"Failed to delete feedback {feedback_id}: {e}")
            raise FeedbackError(f"Could not delete feedback: {str(e)}")


# ==================== Удобная фабрика ====================

def get_feedback_service() -> FeedbackService:
    """Возвращает экземпляр сервиса фидбека"""
    return FeedbackService()