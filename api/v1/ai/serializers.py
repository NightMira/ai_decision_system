# api/v1/ai/serializers.py
"""
Сериализаторы для AI-модуля.

Назначение:
- Сериализация запросов и ответов связанных с генерацией AI.
- Валидация промптов.
- Подготовка данных для клиентов.

Используется:
- В ai/views.py
- При возврате сообщений и истории чатов.
"""

from rest_framework import serializers


class AIRequestSerializer(serializers.Serializer):
    """Сериализатор для отправки запроса к AI"""
    prompt = serializers.CharField(
        required=True,
        min_length=1,
        max_length=10000,
        help_text="Текст запроса пользователя"
    )
    chat_id = serializers.IntegerField(required=False, allow_null=True)


class AIResponseSerializer(serializers.Serializer):
    """Сериализатор ответа от AI"""
    role = serializers.CharField(default="assistant")
    content = serializers.CharField()
    processing_time = serializers.FloatField(required=False)
    model_name = serializers.CharField(required=False)


class TitleGenerationSerializer(serializers.Serializer):
    """Для генерации названия чата"""
    title = serializers.CharField(max_length=120)