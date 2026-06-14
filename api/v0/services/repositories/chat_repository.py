# api/v1/services/repositories/chat_repository.py
from asgiref.sync import sync_to_async
from typing import Optional
from django.db.models import QuerySet
from core.models import Chat
from django.contrib.auth.models import User


class ChatRepository:
    
    @staticmethod
    def get_user_chats_sync(user: User) -> QuerySet[Chat]:
        return Chat.objects.filter(user=user).order_by('-is_pinned', '-updated_at')
    
    @staticmethod
    async def get_user_chats(user: User) -> QuerySet[Chat]:
        return await sync_to_async(ChatRepository.get_user_chats_sync)(user)
    
    @staticmethod
    def get_chat_by_id_sync(chat_id: int, user: User) -> Optional[Chat]:
        try:
            return Chat.objects.get(id=chat_id, user=user)
        except Chat.DoesNotExist:
            return None
    
    @staticmethod
    async def get_chat_by_id(chat_id: int, user: User) -> Optional[Chat]:
        return await sync_to_async(ChatRepository.get_chat_by_id_sync)(chat_id, user)
    
    @staticmethod
    def create_chat_sync(user: User, title: str = "Новый чат") -> Chat:
        return Chat.objects.create(user=user, title=title)
    
    @staticmethod
    async def create_chat(user: User, title: str = "Новый чат") -> Chat:
        return await sync_to_async(ChatRepository.create_chat_sync)(user, title)
    
    @staticmethod
    def update_chat_title_sync(chat: Chat, new_title: str) -> Chat:
        chat.title = new_title[:120]
        chat.save(update_fields=['title', 'updated_at'])
        return chat
    
    @staticmethod
    async def update_chat_title(chat: Chat, new_title: str) -> Chat:
        return await sync_to_async(ChatRepository.update_chat_title_sync)(chat, new_title)
    
    @staticmethod
    def toggle_pin_sync(chat: Chat) -> bool:
        chat.is_pinned = not chat.is_pinned
        chat.save(update_fields=['is_pinned'])
        return chat.is_pinned
    
    @staticmethod
    async def toggle_pin(chat: Chat) -> bool:
        return await sync_to_async(ChatRepository.toggle_pin_sync)(chat)
    
    @staticmethod
    def delete_chat_sync(chat: Chat) -> None:
        chat.delete()
    
    @staticmethod
    async def delete_chat(chat: Chat) -> None:
        await sync_to_async(ChatRepository.delete_chat_sync)(chat)