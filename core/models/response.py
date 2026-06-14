# core/models/response.py
"""
Модель ответа AI (переименована из Response во избежание конфликта с DRF).
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class AIResponse(models.Model):
    request = models.OneToOneField(
        'UserRequest',
        on_delete=models.CASCADE,
        related_name="response",
        verbose_name="Запрос",
    )

    recommendation = models.TextField(_("Ответ модели"))
    model_name = models.CharField(max_length=100, default="qwen2.5:3b")
    processing_time = models.FloatField(_("Время обработки (сек)"), null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Ответ модели"
        verbose_name_plural = "Ответы модели"
        ordering = ['-created_at']

    def __str__(self):
        return f"Ответ на запрос #{self.request_id}"