# api/v1/ai/urls.py
"""
URL-маршруты AI-модуля.
"""

from django.urls import path
from api.v1.ai.views import AIChatView

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai-chat'),
    # В будущем будут добавлены:
    # path('models/', ...),
    # path('stream/', ...),
]