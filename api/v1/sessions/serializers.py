# api/v1/sessions/serializers.py
"""
Сериализаторы для управления сессиями пользователей.

Назначение:
- Валидация и представление данных о пользовательских сессиях.
- Используется для отображения активных устройств.
"""

from rest_framework import serializers
from core.models import UserSession


class UserSessionSerializer(serializers.ModelSerializer):
    """Сериализатор активной сессии пользователя"""
    device_info = serializers.CharField(source='device_info')
    last_active = serializers.DateTimeField(source='created_at')

    class Meta:
        model = UserSession
        fields = [
            'id',
            'device_info',
            'ip_address',
            'created_at',
            'is_active',
        ]
        read_only_fields = ['id', 'created_at', 'ip_address']