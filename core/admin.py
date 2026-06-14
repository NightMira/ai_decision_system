# core/admin.py
"""
Админ-панель Django для управления моделями проекта.

Настройка отображения, поиска и фильтров для всех основных моделей.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    User,
    UserSettings,
    Profile,
    Chat,
    UserRequest,
    AIResponse,
    Feedback,
    Log,
    UserSession,
    MessageReaction,
)


@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    """Расширенная админка для кастомного пользователя"""
    list_display = ('id', 'username', 'email', 'is_verified', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'full_name')
    list_filter = ('is_verified', 'is_active', 'is_staff', 'date_joined')
    ordering = ('-date_joined',)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'avatar', 'created_at')
    search_fields = ('user__username', 'full_name')
    list_filter = ('created_at',)


@admin.register(UserSettings)
class UserSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'language', 'updated_at')
    list_filter = ('theme', 'language')
    search_fields = ('user__username',)


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'is_pinned', 'updated_at')
    search_fields = ('title', 'user__username')
    list_filter = ('is_pinned', 'created_at')
    ordering = ('-updated_at',)


@admin.register(UserRequest)
class UserRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'chat', 'status', 'created_at')
    search_fields = ('text', 'user__username', 'chat__title')
    list_filter = ('status', 'created_at')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AIResponse)
class AIResponseAdmin(admin.ModelAdmin):
    list_display = ('id', 'request', 'model_name', 'processing_time', 'created_at')
    readonly_fields = ('created_at',)
    search_fields = ('recommendation',)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'feedback_type', 'subject', 'is_processed', 'created_at')
    list_filter = ('feedback_type', 'is_processed')
    search_fields = ('subject', 'message')


@admin.register(Log)
class LogAdmin(admin.ModelAdmin):
    list_display = ('level', 'message', 'created_at')
    list_filter = ('level', 'created_at')
    readonly_fields = ('created_at',)


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'device_info', 'ip_address', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user__username', 'ip_address')