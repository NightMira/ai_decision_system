# api/v1/permissions.py
"""
Custom permission classes for API v1.
"""

from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to the owner
        return obj.user == request.user


class IsChatOwner(BasePermission):
    """
    Permission to check if user is the owner of the chat.
    """
    
    def has_object_permission(self, request, view, obj):
        # obj can be Chat or UserRequest (which has chat)
        if hasattr(obj, 'chat'):
            return obj.chat.user == request.user
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return obj.user == request.user


class HasActiveSubscription(BasePermission):
    """
    Permission to check if user has active subscription.
    """
    
    def has_permission(self, request, view):
        # TODO: Implement subscription check
        return True


class HasFeatureAccess(BasePermission):
    """
    Permission to check if user has access to specific feature.
    """
    
    def __init__(self, feature_name):
        self.feature_name = feature_name
    
    def has_permission(self, request, view):
        # TODO: Implement feature flag check
        return True