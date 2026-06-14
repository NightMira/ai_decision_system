# core/models/feedback.py
"""
Модель обратной связи пользователей.

Назначение:
- Хранение обращений пользователей (баги, предложения, вопросы).
- Поддержка модерации (is_processed).
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Feedback(models.Model):
    TYPE_CHOICES = [
        ('bug', 'Ошибка'),
        ('feature', 'Предложение'),
        ('question', 'Вопрос'),
        ('other', 'Другое'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='feedbacks',
        verbose_name="Пользователь"
    )
    subject = models.CharField(_("Тема"), max_length=255)
    message = models.TextField(_("Сообщение"))
    feedback_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default='bug'
    )
    is_processed = models.BooleanField(_("Обработано"), default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Обратная связь"
        verbose_name_plural = "Обратная связь"
        ordering = ['-created_at']

    def __str__(self):
        return f"#{self.id} — {self.subject[:60]}"