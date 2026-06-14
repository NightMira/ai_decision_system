# api/v1/auth/tokens.py
"""
Работа с JWT токенами (создание, обновление, управление cookies).

Назначение:
- Установка httpOnly cookies для access и refresh токенов.
- Безопасное управление токенами для PWA и браузерных клиентов.
- Логика logout (blacklist refresh token).

Используется:
- В auth/views.py
"""

from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings


def get_tokens_for_user(user):
    """
    Генерирует access и refresh токены для пользователя.
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def set_auth_cookies(response, access_token: str, refresh_token: str = None):
    """
    Устанавливает httpOnly cookies для токенов.
    """
    response.set_cookie(
        key=settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token'),
        value=access_token,
        httponly=True,
        secure=settings.DEBUG is False,   # True в production
        samesite='Lax',
        max_age=60 * 60,  # 1 час
    )

    if refresh_token:
        response.set_cookie(
            key='refresh_token',
            value=refresh_token,
            httponly=True,
            secure=settings.DEBUG is False,
            samesite='Lax',
            max_age=60 * 60 * 24 * 7,  # 7 дней
        )

    return response


def clear_auth_cookies(response):
    """Удаляет auth cookies при logout"""
    response.delete_cookie(settings.SIMPLE_JWT.get('AUTH_COOKIE', 'access_token'))
    response.delete_cookie('refresh_token')
    return response