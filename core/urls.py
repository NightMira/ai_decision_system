from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import (
	chat_view,
	feedback_view,
	logout_view,
    global_search_view,
	profile_edit_view,
	profile_view,
	register_view,
	settings_view,
    about_view,
    help_view,
)


urlpatterns = [
	path("", chat_view, name="chat_list"),
    path("register/", register_view, name="register"),

    path("search/", global_search_view, name="global_search"),
    
    # Профиль
    path("profile/", profile_view, name="profile"),
    path("profile/edit/", profile_edit_view, name="profile_edit"),
    
    # Настройки и информация
    path("settings/", settings_view, name="settings"),
    path("about/", about_view, name="about"),
    path("help/", help_view, name="help"),
    path("feedback/", feedback_view, name="feedback"),
    
    # Auth
    path("login/", LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout/", logout_view, name="logout"),
]