from django.contrib.auth.views import LoginView
from django.urls import path

from .views import (
    chat_view,
    logout_view,
    profile_setup_view,
    profile_view,
    register_view,
    search_messages,
    update_settings_view,
)

urlpatterns = [
    # Главная страница
    path(
        "",
        chat_view,
        name="chat_list",
    ),

    # Открытие конкретного чата
    path(
        "chat/<int:chat_id>/",
        chat_view,
        name="chat_detail",
    ),

    # Поиск сообщений
    path(
        "search-messages/",
        search_messages,
        name="search_messages",
    ),

    # Регистрация
    path(
        "register/",
        register_view,
        name="register",
    ),

    # Профиль
    path(
        "profile/",
        profile_view,
        name="profile",
    ),

    # Заполнение профиля
    path(
        "profile/setup/",
        profile_setup_view,
        name="profile_setup",
    ),

    # Вход
    path(
        "login/",
        LoginView.as_view(
            template_name="registration/login.html",
        ),
        name="login",
    ),

    # Выход
    path(
        "logout/",
        logout_view,
        name="logout",
    ),

    # Настройки
    path(
        "settings/update/",
        update_settings_view,
        name="update_settings",
    ),
]