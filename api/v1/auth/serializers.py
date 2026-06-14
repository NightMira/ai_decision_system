# api/v1/auth/serializers.py
"""
Сериализаторы для модуля аутентификации API v1.

Назначение:
- Валидация и сериализация данных для регистрации, входа и работы с токенами.
- Поддержка кастомной модели пользователя (CustomUser).

Используется:
- В auth/views.py
- При регистрации и получении токенов.

Не содержит:
- Бизнес-логику (только валидацию и преобразование данных).
- Работа с JWT (это в tokens.py).
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации нового пользователя"""
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class LoginSerializer(serializers.Serializer):
    """Сериализатор для входа (получение JWT токенов)"""
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class TokenRefreshSerializer(serializers.Serializer):
    """Сериализатор для обновления access-токена"""
    refresh = serializers.CharField()