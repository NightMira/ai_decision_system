# core/models/log.py
"""
Модель логов системы и ответов AI.

Назначение:
- Хранение ответов модели (AIResponse).
- Системные логи (Log).
"""

from django.db import models
from django.utils.translation import gettext_lazy as _

class Log(models.Model):
    """Системные логи"""
    LEVEL_CHOICES = [
        ("INFO", "INFO"),
        ("WARNING", "WARNING"),
        ("ERROR", "ERROR"),
    ]

    level = models.CharField(
        max_length=10,
        choices=LEVEL_CHOICES,
        default="INFO"
    )
    message = models.TextField(_("Сообщение"))
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Лог"
        verbose_name_plural = "Логи"
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.level}] {self.created_at:%Y-%m-%d %H:%M}"