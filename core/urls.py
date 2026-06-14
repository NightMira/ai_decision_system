# core/urls.py
"""
URL-маршруты для HTML-страниц (тонкие views).

Все данные загружаются через API v1.
"""

from django.urls import path
from django.views.generic import TemplateView

from .views import (
    chat_view,
    register_view,
    login_view,
    logout_view,
    profile_view,
    profile_edit_view,
    settings_view,
    about_view,
    help_view,
    feedback_view,
)

urlpatterns = [
    # Главная страница чата
    path("", chat_view, name="chat_list"),

    # Аутентификация
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),

    # Профиль
    path("profile/", profile_view, name="profile"),
    path("profile/edit/", profile_edit_view, name="profile_edit"),

    # Настройки и информация
    path("settings/", settings_view, name="settings"),
    path("about/", about_view, name="about"),
    path("help/", help_view, name="help"),
    path("feedback/", feedback_view, name="feedback"),
]