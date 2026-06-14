# core/views/profile_views.py
"""
Представления, связанные с профилем пользователя.
Только рендеринг HTML — все данные загружаются и сохраняются через API.
"""

from api.v0.authentication import login_required_jwt
from django.http import HttpResponse
from django.shortcuts import render


@login_required_jwt
def profile_view(request) -> HttpResponse:
    """
    Страница просмотра профиля.
    Данные загружаются через API: GET /api/v1/user/profile/
    """
    return render(request, "profile/profile.html", {
        "title": "Профиль"
    })


@login_required_jwt
def profile_edit_view(request) -> HttpResponse:
    """
    Страница редактирования профиля.
    Данные загружаются и сохраняются через API.
    """
    return render(request, "profile/profile_edit.html", {
        "title": "Редактирование профиля"
    })