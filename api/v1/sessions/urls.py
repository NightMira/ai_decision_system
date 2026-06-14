# api/v1/sessions/urls.py
"""
URL-маршруты для управления сессиями пользователя.
"""

from django.urls import path
from api.v1.sessions.views import (
    SessionListView,
    SessionTerminateView,
    SessionTerminateAllView,
)

urlpatterns = [
    path('', SessionListView.as_view(), name='session-list'),
    path('<int:session_id>/terminate/', SessionTerminateView.as_view(), name='session-terminate'),
    path('terminate-all/', SessionTerminateAllView.as_view(), name='session-terminate-all'),
]