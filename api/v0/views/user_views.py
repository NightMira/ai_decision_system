# api/v1/views/user_views.py
"""
API views для управления пользовательскими настройками и профилем.
Используют сервисный слой для бизнес-логики.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404

from api.v0.services.user_settings_service import UserSettingsService
from api.v0.services.notification_service import NotificationService
from api.v0.services.exceptions import (
    InvalidThemeError,
    InvalidLanguageError,
    UserNotFoundError,
    SettingsError
)

import logging

logger = logging.getLogger(__name__)

# Инициализация сервисов
settings_service = UserSettingsService()
notification_service = NotificationService()


class UserThemeView(APIView):
    """
    GET  /api/v1/user/theme/     — Получить текущую тему
    POST /api/v1/user/theme/     — Изменить тему
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        """Получить текущую тему пользователя"""
        try:
            theme = settings_service.get_theme(request.user)
            
            return Response({
                "status": "success",
                "data": {
                    "theme": theme
                }
            })
        except Exception as e:
            logger.error(f"Failed to get theme: {e}")
            return Response({
                "status": "error",
                "message": "Failed to retrieve theme settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """Изменить тему пользователя"""
        theme = request.data.get('theme')
        
        try:
            old_theme, new_theme = settings_service.update_theme(
                user=request.user,
                theme=theme
            )
            
            # Отправляем уведомление об успешном изменении
            notification_service.send_toast(
                request=request,
                message=f"Тема изменена с '{old_theme}' на '{new_theme}'",
                level="success"
            )
            
            logger.info(f"User {request.user.username} changed theme: {old_theme} → {new_theme}")
            
            return Response({
                "status": "success",
                "message": "Theme updated successfully",
                "data": {
                    "theme": new_theme,
                    "old_theme": old_theme
                }
            })
            
        except InvalidThemeError as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Failed to update theme: {e}")
            return Response({
                "status": "error",
                "message": "Failed to update theme settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserLanguageView(APIView):
    """
    GET  /api/v1/user/language/   — Получить текущий язык
    POST /api/v1/user/language/   — Изменить язык
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        """Получить текущий язык пользователя"""
        try:
            language = settings_service.get_language(request.user)
            
            return Response({
                "status": "success",
                "data": {
                    "language": language
                }
            })
        except Exception as e:
            logger.error(f"Failed to get language: {e}")
            return Response({
                "status": "error",
                "message": "Failed to retrieve language settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """Изменить язык пользователя"""
        language = request.data.get('language')
        
        try:
            old_language, new_language = settings_service.update_language(
                user=request.user,
                language=language
            )
            
            # Отправляем уведомление об успешном изменении
            notification_service.send_toast(
                request=request,
                message=f"Язык изменён с '{old_language}' на '{new_language}'",
                level="success"
            )
            
            logger.info(f"User {request.user.username} changed language: {old_language} → {new_language}")
            
            return Response({
                "status": "success",
                "message": "Language updated successfully",
                "data": {
                    "language": new_language,
                    "old_language": old_language
                }
            })
            
        except InvalidLanguageError as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Failed to update language: {e}")
            return Response({
                "status": "error",
                "message": "Failed to update language settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserSettingsView(APIView):
    """
    GET /api/v1/user/settings/ — Получить все настройки пользователя
    PUT /api/v1/user/settings/ — Обновить несколько настроек сразу
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        """Получить все настройки пользователя"""
        try:
            settings = settings_service.get_all_settings(request.user)
            
            # Получаем дополнительную информацию о пользователе
            user_data = {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email,
                "full_name": getattr(request.user, 'full_name', ''),
                "date_joined": request.user.date_joined.isoformat() if request.user.date_joined else None,
            }
            
            # Добавляем информацию из профиля, если есть
            if hasattr(request.user, 'profile'):
                user_data["avatar"] = request.user.profile.avatar.url if request.user.profile.avatar else None
                user_data["bio"] = request.user.profile.bio if hasattr(request.user.profile, 'bio') else ''
            
            return Response({
                "status": "success",
                "data": {
                    **settings,
                    "user": user_data
                }
            })
            
        except Exception as e:
            logger.error(f"Failed to get settings: {e}")
            return Response({
                "status": "error",
                "message": "Failed to retrieve user settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def put(self, request):
        """Обновить несколько настроек одновременно"""
        theme = request.data.get('theme')
        language = request.data.get('language')
        
        try:
            updated_settings = settings_service.update_multiple_settings(
                user=request.user,
                theme=theme,
                language=language
            )
            
            notification_service.send_toast(
                request=request,
                message="Настройки успешно обновлены",
                level="success"
            )
            
            return Response({
                "status": "success",
                "message": "Settings updated successfully",
                "data": updated_settings
            })
            
        except (InvalidThemeError, InvalidLanguageError) as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except Exception as e:
            logger.error(f"Failed to update settings: {e}")
            return Response({
                "status": "error",
                "message": "Failed to update settings"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class UserProfileView(APIView):
    """
    GET    /api/v1/user/profile/     — Получить профиль пользователя
    PATCH  /api/v1/user/profile/     — Обновить профиль
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        """Получить профиль пользователя"""
        try:
            # Базовая информация
            profile_data = {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email,
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "date_joined": request.user.date_joined.isoformat(),
                "last_login": request.user.last_login.isoformat() if request.user.last_login else None,
            }
            
            # Расширенная информация из профиля
            if hasattr(request.user, 'profile'):
                profile = request.user.profile
                profile_data.update({
                    "avatar": profile.avatar.url if profile.avatar else None,
                    "bio": getattr(profile, 'bio', ''),
                    "full_name": getattr(profile, 'full_name', ''),
                    "phone": getattr(profile, 'phone', ''),
                })
            
            return Response({
                "status": "success",
                "data": profile_data
            })
            
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            return Response({
                "status": "error",
                "message": "Failed to retrieve user profile"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def patch(self, request):
        """Обновить профиль пользователя"""
        try:
            update_data = {
                'first_name': request.data.get('first_name'),
                'last_name': request.data.get('last_name'),
                'email': request.data.get('email'),
                'bio': request.data.get('bio'),
                'full_name': request.data.get('full_name'),
                'phone': request.data.get('phone'),
            }
            
            # Удаляем None значения
            update_data = {k: v for k, v in update_data.items() if v is not None}
            
            if not update_data:
                return Response({
                    "status": "error",
                    "message": "No data to update"
                }, status=status.HTTP_400_BAD_REQUEST)
            
            updated_profile = settings_service.update_profile(
                user=request.user,
                **update_data
            )
            
            notification_service.send_toast(
                request=request,
                message="Профиль успешно обновлён",
                level="success"
            )
            
            return Response({
                "status": "success",
                "message": "Profile updated successfully",
                "data": updated_profile
            })
            
        except Exception as e:
            logger.error(f"Failed to update profile: {e}")
            return Response({
                "status": "error",
                "message": "Failed to update profile"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)