# api/v1/services/user_settings_service.py
"""
Сервис для управления настройками пользователя.
Single Responsibility: только настройки и профиль пользователя.
"""

from typing import Dict, Tuple, Optional
import logging
from django.contrib.auth.models import User
from core.models import UserSettings
from api.v0.services.exceptions import InvalidThemeError, InvalidLanguageError

logger = logging.getLogger(__name__)


class UserSettingsService:
    """Сервис для работы с настройками пользователя"""
    
    VALID_THEMES = ['system', 'standard', 'premium', 'dark', 'light']
    VALID_LANGUAGES = ['ru', 'en']
    
    def __init__(self):
        self._cache = {}  # Простой кэш (можно заменить на Redis)
    
    def _get_or_create_settings(self, user: User) -> UserSettings:
        """Получить или создать настройки пользователя"""
        settings, _ = UserSettings.objects.get_or_create(user=user)
        return settings
    
    def get_theme(self, user: User) -> str:
        """Получить тему пользователя"""
        settings = self._get_or_create_settings(user)
        return settings.theme
    
    def get_language(self, user: User) -> str:
        """Получить язык пользователя"""
        settings = self._get_or_create_settings(user)
        return settings.language
    
    def update_theme(self, user: User, theme: str) -> Tuple[str, str]:
        """
        Обновить тему пользователя.
        Returns: (old_theme, new_theme)
        """
        if not theme or theme not in self.VALID_THEMES:
            raise InvalidThemeError(
                f"Invalid theme. Must be one of: {', '.join(self.VALID_THEMES)}"
            )
        
        settings = self._get_or_create_settings(user)
        old_theme = settings.theme
        
        if old_theme == theme:
            return old_theme, old_theme
        
        settings.theme = theme
        settings.save(update_fields=['theme', 'updated_at'])
        
        # Очищаем кэш
        self._cache.pop(user.id, None)
        
        return old_theme, theme
    
    def update_language(self, user: User, language: str) -> Tuple[str, str]:
        """
        Обновить язык пользователя.
        Returns: (old_language, new_language)
        """
        if not language or language not in self.VALID_LANGUAGES:
            raise InvalidLanguageError(
                f"Invalid language. Must be one of: {', '.join(self.VALID_LANGUAGES)}"
            )
        
        settings = self._get_or_create_settings(user)
        old_language = settings.language
        
        if old_language == language:
            return old_language, old_language
        
        settings.language = language
        settings.save(update_fields=['language', 'updated_at'])
        
        # Очищаем кэш
        self._cache.pop(user.id, None)
        
        return old_language, language
    
    def get_all_settings(self, user: User) -> Dict[str, str]:
        """Получить все настройки пользователя"""
        # Проверяем кэш
        if user.id in self._cache:
            return self._cache[user.id]
        
        settings = self._get_or_create_settings(user)
        result = {
            "theme": settings.theme,
            "language": settings.language,
        }
        
        # Сохраняем в кэш
        self._cache[user.id] = result
        
        return result
    
    def update_multiple_settings(
        self,
        user: User,
        theme: Optional[str] = None,
        language: Optional[str] = None
    ) -> Dict[str, str]:
        """Обновить несколько настроек одновременно"""
        settings = self._get_or_create_settings(user)
        updated = {}
        
        if theme is not None:
            if theme not in self.VALID_THEMES:
                raise InvalidThemeError(
                    f"Invalid theme. Must be one of: {', '.join(self.VALID_THEMES)}"
                )
            settings.theme = theme
            updated['theme'] = theme
        
        if language is not None:
            if language not in self.VALID_LANGUAGES:
                raise InvalidLanguageError(
                    f"Invalid language. Must be one of: {', '.join(self.VALID_LANGUAGES)}"
                )
            settings.language = language
            updated['language'] = language
        
        if updated:
            settings.save(update_fields=list(updated.keys()) + ['updated_at'])
            self._cache.pop(user.id, None)
        
        return self.get_all_settings(user)
    
    def update_profile(self, user: User, **kwargs) -> Dict:
        """Обновить профиль пользователя"""
        # Обновляем основные поля User
        user_fields = ['first_name', 'last_name', 'email']
        user_updated = False
        
        for field in user_fields:
            if field in kwargs and kwargs[field]:
                setattr(user, field, kwargs[field])
                user_updated = True
        
        if user_updated:
            user.save(update_fields=user_fields)
        
        # Обновляем расширенный профиль
        profile_updated = {}
        if hasattr(user, 'profile'):
            profile = user.profile
            profile_fields = ['bio', 'full_name', 'phone']
            
            for field in profile_fields:
                if field in kwargs and kwargs[field]:
                    setattr(profile, field, kwargs[field])
                    profile_updated[field] = kwargs[field]
            
            if profile_updated:
                profile.save(update_fields=list(profile_updated.keys()))
        
        # Возвращаем обновлённые данные
        result = {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
        }
        
        if hasattr(user, 'profile'):
            result.update({
                "bio": getattr(user.profile, 'bio', ''),
                "full_name": getattr(user.profile, 'full_name', ''),
                "phone": getattr(user.profile, 'phone', ''),
            })
        
        return result