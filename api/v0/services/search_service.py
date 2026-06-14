# api/v1/services/search_service.py
from django.contrib.auth.models import User
from core.models import Chat, UserRequest, Response


class SearchService:
    """Сервис для поиска по чатам и сообщениям"""
    
    @staticmethod
    def search(user: User, query: str) -> list:
        results = []
        
        # 1. Поиск в названиях чатов
        chats = Chat.objects.filter(
            user=user,
            title__icontains=query
        ).order_by('-updated_at')[:10]
        
        for chat in chats:
            results.append({
                "type": "chat",
                "chat_id": chat.id,
                "chat_title": chat.title,
                "snippet": chat.title,
                "match_type": "title"
            })
        
        # 2. Поиск в сообщениях пользователя
        user_messages = UserRequest.objects.filter(
            user=user,
            text__icontains=query
        ).select_related('chat')[:15]
        
        for msg in user_messages:
            results.append({
                "type": "message",
                "chat_id": msg.chat.id,
                "message_id": msg.id,
                "chat_title": msg.chat.title,
                "snippet": msg.text[:140] + ("..." if len(msg.text) > 140 else ""),
                "match_type": "user_message"
            })
        
        # 3. Поиск в ответах модели
        ai_responses = Response.objects.filter(
            request__user=user,
            recommendation__icontains=query
        ).select_related('request__chat')[:15]
        
        for resp in ai_responses:
            results.append({
                "type": "message",
                "chat_id": resp.request.chat.id,
                "message_id": resp.request.id,
                "chat_title": resp.request.chat.title,
                "snippet": resp.recommendation[:140] + ("..." if len(resp.recommendation) > 140 else ""),
                "match_type": "assistant_message"
            })
        
        # Убираем дубликаты
        seen = set()
        unique_results = []
        for item in results:
            key = (item.get('chat_id'), item.get('message_id'))
            if key not in seen:
                seen.add(key)
                unique_results.append(item)
        
        return unique_results