from django.urls import path

from .views import chat_view, register_view
from django.urls import path
from django.contrib.auth import views as auth_views

urlpatterns = [
     # Основной чат
    path("", chat_view, name="chat_list"),

    # Регистрация
    path("register/", register_view, name="register"),

    # Вход
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login",
    ),

    # Выход
    path(
        "logout/",
        auth_views.LogoutView.as_view(next_page="login"),
        name="logout",
    ),
]