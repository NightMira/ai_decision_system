# core/views/settings_views.py
"""
Представления, связанные с настройками пользователя.
Только рендеринг HTML — данные загружаются и сохраняются через API.
"""

from api.v0.authentication import login_required_jwt
from django.http import HttpResponse
from django.shortcuts import render


@login_required_jwt
def settings_view(request) -> HttpResponse:
    """
    Страница настроек пользователя (тема, язык и т.д.).
    Данные загружаются через API: GET /api/v1/user/settings/
    Сохраняются через API: PUT /api/v1/user/settings/
    """
    return render(request, "profile/settings.html", {
        "title": "Настройки"
    })