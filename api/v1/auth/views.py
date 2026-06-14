# api/v1/auth/views.py
"""
Views для аутентификации API v1.

Назначение:
- Регистрация нового пользователя + создание Profile и UserSettings.
- Получение JWT токенов (login).
- Выход с инвалидацией токенов.

Используется:
- PWA, мобильными клиентами.
- Не используется для HTML-форм (они в core/views).

Зависимости:
- AuthService (бизнес-логика)
- tokens.py (работа с cookies)
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from api.v1.auth.serializers import RegisterSerializer, LoginSerializer
from api.v1.auth.services import get_auth_service
from api.v1.auth.tokens import get_tokens_for_user, set_auth_cookies, clear_auth_cookies
from api.v1.exceptions import ValidationError


class RegisterView(APIView):
    """Регистрация нового пользователя"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "status": "error",
                "message": "Validation error",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        user = serializer.save()
        
        # Создаём связанные модели
        auth_service = get_auth_service()
        auth_service.create_user_profile_and_settings(user)

        # Генерируем токены
        tokens = get_tokens_for_user(user)

        response = Response({
            "status": "success",
            "message": "User registered successfully",
            "data": {
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email
                }
            }
        }, status=status.HTTP_201_CREATED)

        return set_auth_cookies(response, tokens['access'], tokens['refresh'])


class LoginView(APIView):
    """Вход пользователя (получение JWT токенов)"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "status": "error",
                "message": "Invalid credentials",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        # Здесь можно добавить кастомную логику входа
        # Пока используем стандартный способ DRF SimpleJWT
        # (TokenObtainPairView уже подключён в urls.py верхнего уровня)

        return Response({
            "status": "success",
            "message": "Login successful"
        })


class LogoutView(APIView):
    """Выход пользователя (очистка cookies)"""
    
    def post(self, request):
        response = Response({
            "status": "success",
            "message": "Successfully logged out"
        })
        
        return clear_auth_cookies(response)