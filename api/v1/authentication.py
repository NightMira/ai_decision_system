# api/v1/authentication.py
"""
Модуль аутентификации API v1.

Назначение:
- JWT-аутентификация через HTTP Header (основной способ).
- JWT-аутентификация через httpOnly cookie (для PWA и браузерных клиентов).
- Расширенная обработка ошибок и логирование.
- Поддержка кастомной модели пользователя (CustomUser).

Используется:
- Всеми API views (через REST_FRAMEWORK).
- PWA, мобильными клиентами и внешними интеграциями.

Не содержит:
- Бизнес-логику login/logout.
- Создание/обновление токенов (это в api/v1/auth/tokens.py).
- HTML-формы аутентификации.

Зависимости:
- rest_framework_simplejwt
- core.models.user.CustomUser
"""

import logging

from django.conf import settings
from django.contrib.auth import get_user_model

from rest_framework import exceptions
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

logger = logging.getLogger(__name__)




class JWTAuthenticationFromHeader(JWTAuthentication):
    """
    Основная JWT-аутентификация через Authorization: Bearer <token>.
    Используется большинством клиентов (PWA, мобильные приложения, внешние сервисы).
    """

    def authenticate(self, request):
        header = self.get_header(request)
        if header is None:
            return None

        raw_token = self.get_raw_token(header)
        if raw_token is None:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
        except TokenError as exc:
            logger.warning(
                "JWT validation failed from header. IP=%s Reason=%s",
                request.META.get('REMOTE_ADDR'),
                str(exc)
            )
            raise exceptions.AuthenticationFailed("Токен недействителен или истёк") from exc
        except InvalidToken as exc:
            logger.warning("Invalid JWT token from header")
            raise exceptions.AuthenticationFailed("Неверный формат токена") from exc

        user = self.get_user(validated_token)
        if user is None:
            raise exceptions.AuthenticationFailed("Пользователь не найден")

        if not user.is_active:
            raise exceptions.AuthenticationFailed("Аккаунт пользователя отключён")

        return user, validated_token


class JWTAuthenticationFromCookie(JWTAuthentication):
    """
    JWT-аутентификация через httpOnly cookie.
    Используется браузерными клиентами (PWA) для защиты от XSS.
    """

    def authenticate(self, request):
        cookie_name = settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token')
        raw_token = request.COOKIES.get(cookie_name)

        if not raw_token:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
        except (TokenError, InvalidToken):
            # Не логируем как ошибку — просто нет валидного токена в cookie
            return None

        user = self.get_user(validated_token)
        if user is None or not user.is_active:
            return None

        return user, validated_token