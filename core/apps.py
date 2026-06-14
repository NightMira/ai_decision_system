# core/apps.py
"""
Конфигурация приложения core.

Отвечает за:
- Загрузку signals при старте приложения.
- Настройку метаданных приложения.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = "Core — Основное приложение"

    def ready(self):
        """Импорт signals при готовности приложения"""
        import core.signals