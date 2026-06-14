# core/signals.py
"""
Сигналы Django для автоматического создания связанных моделей.

Создаёт:
- Profile
- UserSettings
при создании нового пользователя.
"""

from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .models import Profile, UserSettings

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_profile_and_settings(sender, instance, created, **kwargs):
    """Создаём Profile и UserSettings при регистрации пользователя"""
    if created:
        Profile.objects.get_or_create(
            user=instance,
            defaults={"full_name": instance.get_full_name()}
        )
        UserSettings.objects.get_or_create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Сохраняем профиль при обновлении пользователя"""
    if hasattr(instance, 'profile'):
        instance.profile.save()