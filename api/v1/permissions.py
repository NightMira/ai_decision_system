# api/v1/permissions.py
"""
Custom permission classes for API v1.

Назначение:
- Проверка прав доступа на уровне объектов и представлений.
- Поддержка ownership (владелец чата, сообщения и т.д.).
- Заготовки под подписки и feature flags.

Используется:
- В views (permission_classes).
- Для защиты чатов, сообщений и пользовательских данных.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """
    Разрешает чтение всем, а изменение только владельцу объекта.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner
        return getattr(obj, 'user', None) == request.user


class IsChatOwner(BasePermission):
    """
    Проверяет, является ли пользователь владельцем чата.
    Поддерживает объекты Chat и UserRequest (через chat).
    """

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'chat'):
            return obj.chat.user == request.user
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return False


class HasActiveSubscription(BasePermission):
    """
    Проверка наличия активной подписки (заглушка).
    Будет использоваться для ограничения функционала Premium.
    """

    def has_permission(self, request, view):
        # TODO: Реализовать проверку подписки
        return True


class HasFeatureAccess(BasePermission):
    """
    Проверка доступа к конкретной функции (feature flag).
    """

    def __init__(self, feature_name: str):
        self.feature_name = feature_name

    def has_permission(self, request, view):
        # TODO: Реализовать систему feature flags
        return True