# core/models/user.py
"""
Модели пользователя и связанные с ним настройки.

Включает:
- CustomUser (основная модель)
- UserSettings
- UserSession (для управления JWT сессиями)
"""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from config import settings


class CustomUser(AbstractUser):
    """Кастомная модель пользователя"""
    
    email = models.EmailField(
        _('email address'),
        unique=True,
        blank=False,
        null=False,
    )
    
    is_verified = models.BooleanField(
        _('email подтверждён'),
        default=False,
    )

    last_logout = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ['-updated_at']

    def __str__(self):
        return self.username or self.email


class UserSettings(models.Model):
    """Настройки пользователя (тема, язык и т.д.)"""
    
    THEME_CHOICES = [
        ("system", "Системная"),
        ("standard", "Стандартная"),
        ("premium", "Премиум"),
        ("dark", "Тёмная"),
        ("light", "Светлая"),
    ]

    LANGUAGE_CHOICES = [
        ("ru", "Русский"),
        ("en", "English"),
    ]

    user = models.OneToOneField(
        'CustomUser',
        on_delete=models.CASCADE,
        related_name="settings",
        verbose_name="Пользователь",
    )

    theme = models.CharField(
        _("Тема"), max_length=20, choices=THEME_CHOICES, default="standard"
    )
    language = models.CharField(
        _("Язык"), max_length=10, choices=LANGUAGE_CHOICES, default="ru"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Настройки пользователя"
        verbose_name_plural = "Настройки пользователей"

    def __str__(self):
        return f"Настройки {self.user.username}"


class UserSession(models.Model):
    """Сессии пользователя для управления JWT"""
    user = models.OneToOneField(
    	settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE, 
        related_name='sessions'
    )
    refresh_token_jti = models.CharField(max_length=255, unique=True)
    device_info = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Сессия пользователя"
        verbose_name_plural = "Сессии пользователей"

    def __str__(self):
        return f"{self.user.username} - {self.created_at}"