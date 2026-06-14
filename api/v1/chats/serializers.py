# api/v1/chats/serializers.py
"""
Сериализаторы для модуля чатов.

Назначение:
- Валидация и преобразование данных чатов и сообщений.
- Подготовка ответов для клиентов.
"""

from rest_framework import serializers
from core.models import Chat, UserRequest, AIResponse


class ChatSerializer(serializers.ModelSerializer):
    """Сериализатор списка чатов"""
    message_count = serializers.IntegerField(read_only=True, source='userrequest_set.count')

    class Meta:
        model = Chat
        fields = ['id', 'title', 'is_pinned', 'created_at', 'updated_at', 'message_count']
        read_only_fields = ['created_at', 'updated_at', 'message_count']


class ChatDetailSerializer(serializers.ModelSerializer):
    """Детальная информация о чате с последними сообщениями"""
    messages = serializers.SerializerMethodField()

    class Meta:
        model = Chat
        fields = ['id', 'title', 'is_pinned', 'created_at', 'updated_at', 'messages']

    def get_messages(self, obj):
        """Возвращает последние сообщения чата"""
        requests = obj.userrequest_set.select_related('response').order_by('-created_at')[:20]
        data = []
        for req in reversed(requests):
            data.append({
                "id": req.id,
                "role": "user",
                "content": req.text,
                "created_at": req.created_at.isoformat()
            })
            if hasattr(req, 'response') and req.response:
                data.append({
                    "id": req.response.id,
                    "role": "assistant",
                    "content": req.response.recommendation,
                    "processing_time": req.response.processing_time,
                    "created_at": req.response.created_at.isoformat()
                })
        return data