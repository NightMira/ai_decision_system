# core/views/info_views.py
"""
Информационные и вспомогательные страницы проекта.
Только рендеринг HTML — без бизнес-логики.
Отправка обратной связи выполняется через API.
"""

from api.v0.authentication import login_required_jwt
from django.http import HttpResponse
from django.shortcuts import render


@login_required_jwt
def about_view(request) -> HttpResponse:
    """Сведения о проекте / About"""
    return render(request, "profile/about.html", {
        "title": "Сведения о проекте",
        "page": "about"
    })


@login_required_jwt
def help_view(request) -> HttpResponse:
    """Помощь и FAQ"""
    return render(request, "profile/help.html", {
        "title": "Помощь",
        "page": "help"
    })


@login_required_jwt
def feedback_view(request) -> HttpResponse:
    """
    Страница обратной связи.
    Форма отправляется через API (JavaScript).
    """
    return render(request, "profile/feedback.html", {
        "title": "Обратная связь",
        "page": "feedback"
    })