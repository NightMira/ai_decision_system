# core/views/chat_views.py
"""
Основные представления для работы с чатом.
Только рендеринг HTML — все данные загружаются через API.
"""

from django.http import HttpResponse
# from api.v0.authentication import login_required_jwt
from django.shortcuts import render

# @login_required_jwt
def chat_view(request) -> HttpResponse:
    """
    Главная страница чата.
    Не содержит бизнес-логики — только рендеринг шаблона.
    Все данные (чаты, сообщения) загружаются через API из JavaScript.
    """
    return render(request, "chat.html")