# api/v1/chats/urls.py
"""
URL-маршруты для управления чатами.
"""

from django.urls import path
from api.v1.chats.views import (
    ChatListView,
    ChatDetailView,
    ChatPinView,
)

urlpatterns = [
    path('', ChatListView.as_view(), name='chat-list'),
    path('<int:chat_id>/', ChatDetailView.as_view(), name='chat-detail'),
    path('<int:chat_id>/pin/', ChatPinView.as_view(), name='chat-pin'),
]