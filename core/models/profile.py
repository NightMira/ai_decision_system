# core/models/profile.py
"""
Модель профиля пользователя.
"""

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Profile(models.Model):
    user = models.OneToOneField(
    settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="Пользователь",
    )
    full_name = models.CharField(
        _("Полное имя"), 
        max_length=255, 
        blank=True
    )

    avatar = models.ImageField(
        _("Аватар"),
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Профиль"
        verbose_name_plural = "Профили"

    def __str__(self):
        return f"Профиль {self.user.username}"