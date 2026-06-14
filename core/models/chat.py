# core/models/chat.py
"""
Модели чатов и сообщений.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from core.models.response import AIResponse


class Chat(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chats",
        verbose_name="Пользователь"
    )
    title = models.CharField(_("Название"), max_length=255, default="Новый чат")
    is_pinned = models.BooleanField(_("Закреплён"), default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Чат"
        verbose_name_plural = "Чаты"
        ordering = ['-is_pinned', '-updated_at']

    def __str__(self):
        return self.title


class UserRequest(models.Model):
    STATUS_CHOICES = [
        ("NEW", "Новый"),
        ("PROCESSING", "Обрабатывается"),
        ("COMPLETED", "Завершён"),
        ("ERROR", "Ошибка"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="requests"
    )
    chat = models.ForeignKey(
        Chat, 
        on_delete=models.CASCADE, 
        related_name="requests"
    )

    text = models.TextField(_("Запрос"))
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default="NEW"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Запрос пользователя"
        verbose_name_plural = "Запросы пользователей"
        ordering = ["created_at"]

    def __str__(self):
        return f"Запрос #{self.id} в чат {self.chat_id}"


class MessageReaction(models.Model):
    REACTION_TYPES = [
        ('like', '👍 Like'),
        ('dislike', '👎 Dislike'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.ForeignKey(
        AIResponse,
        on_delete=models.CASCADE,
        related_name="reactions"
    )
    reaction = models.CharField(max_length=10, choices=REACTION_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'message']
        verbose_name = "Реакция на сообщение"
        verbose_name_plural = "Реакции на сообщения"