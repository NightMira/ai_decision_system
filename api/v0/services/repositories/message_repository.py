# api/v1/services/repositories/message_repository.py
from asgiref.sync import sync_to_async
from typing import Optional, List, Tuple
from django.db.models import QuerySet
from core.models import UserRequest, Response, Chat
from django.contrib.auth.models import User


class MessageRepository:
    """Репозиторий для операций с сообщениями"""
    
    @staticmethod
    def get_chat_history_sync(chat: Chat, limit: int = 50) -> List[Tuple[UserRequest, Optional[Response]]]:
        """Синхронная версия (для использования внутри sync_to_async)"""
        user_requests = UserRequest.objects.filter(
            chat=chat
        ).select_related('response').order_by('created_at')[:limit]
        return [(req, req.response if hasattr(req, 'response') else None) for req in user_requests]
    
    @staticmethod
    async def get_chat_history(chat: Chat, limit: int = 50) -> List[Tuple[UserRequest, Optional[Response]]]:
        """Асинхронная версия"""
        return await sync_to_async(MessageRepository.get_chat_history_sync)(chat, limit)
    
    @staticmethod
    def create_user_request_sync(user: User, chat: Chat, text: str) -> UserRequest:
        """Синхронная версия"""
        return UserRequest.objects.create(
            user=user,
            chat=chat,
            text=text.strip(),
            status="PROCESSING"
        )
    
    @staticmethod
    async def create_user_request(user: User, chat: Chat, text: str) -> UserRequest:
        """Асинхронная версия"""
        return await sync_to_async(MessageRepository.create_user_request_sync)(user, chat, text)
    
    @staticmethod
    def create_response_sync(user_request: UserRequest, answer: str, processing_time: float, model_name: str) -> Response:
        """Синхронная версия"""
        return Response.objects.create(
            request=user_request,
            recommendation=answer,
            processing_time=processing_time,
            model_name=model_name
        )
    
    @staticmethod
    async def create_response(user_request: UserRequest, answer: str, processing_time: float, model_name: str) -> Response:
        """Асинхронная версия"""
        return await sync_to_async(MessageRepository.create_response_sync)(user_request, answer, processing_time, model_name)
    
    @staticmethod
    def get_user_request_by_id_sync(message_id: int, user: User) -> Optional[UserRequest]:
        """Синхронная версия"""
        try:
            return UserRequest.objects.select_related('chat', 'response').get(id=message_id, user=user)
        except UserRequest.DoesNotExist:
            return None
    
    @staticmethod
    async def get_user_request_by_id(message_id: int, user: User) -> Optional[UserRequest]:
        """Асинхронная версия"""
        return await sync_to_async(MessageRepository.get_user_request_by_id_sync)(message_id, user)
    
    @staticmethod
    def update_user_request_status_sync(user_request: UserRequest, status: str) -> None:
        """Синхронная версия"""
        user_request.status = status
        user_request.save(update_fields=['status', 'updated_at'])
    
    @staticmethod
    async def update_user_request_status(user_request: UserRequest, status: str) -> None:
        """Асинхронная версия"""
        await sync_to_async(MessageRepository.update_user_request_status_sync)(user_request, status)
    
    @staticmethod
    def update_user_request_text_sync(user_request: UserRequest, new_text: str) -> None:
        """Синхронная версия"""
        user_request.text = new_text.strip()
        user_request.save(update_fields=['text'])
    
    @staticmethod
    async def update_user_request_text(user_request: UserRequest, new_text: str) -> None:
        """Асинхронная версия"""
        await sync_to_async(MessageRepository.update_user_request_text_sync)(user_request, new_text)
    
    @staticmethod
    def update_response_sync(response: Response, new_answer: str, processing_time: float) -> None:
        """Синхронная версия"""
        response.recommendation = new_answer
        response.processing_time = processing_time
        response.save(update_fields=['recommendation', 'processing_time'])
    
    @staticmethod
    async def update_response(response: Response, new_answer: str, processing_time: float) -> None:
        """Асинхронная версия"""
        await sync_to_async(MessageRepository.update_response_sync)(response, new_answer, processing_time)