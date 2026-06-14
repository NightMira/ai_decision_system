# api/v1/users/serializers.py
"""
Сериализаторы для модуля пользователей.

Назначение:
- Валидация и преобразование данных профиля и настроек пользователя.
"""

from rest_framework import serializers
from core.models import User, UserSettings, Profile


class UserProfileSerializer(serializers.ModelSerializer):
    """Полная информация о профиле пользователя"""
    settings = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name', 'avatar',
            'is_verified', 'date_joined', 'last_login', 'settings'
        ]
        read_only_fields = ['id', 'username', 'email', 'date_joined', 'last_login']

    def get_settings(self, obj):
        try:
            settings = obj.settings
            return {
                'theme': settings.theme,
                'language': settings.language,
            }
        except UserSettings.DoesNotExist:
            return None


class UserSettingsUpdateSerializer(serializers.ModelSerializer):
    """Обновление настроек пользователя"""
    class Meta:
        model = UserSettings
        fields = ['theme', 'language']


class ProfileUpdateSerializer(serializers.ModelSerializer):
    """Обновление профиля пользователя"""
    class Meta:
        model = Profile
        fields = ['full_name', 'bio', 'avatar']