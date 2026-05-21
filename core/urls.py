from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import (
	chat_view,
	logout_view,
	profile_setup_view,
	profile_view,
	register_view,
	update_settings_view,
)


urlpatterns = [
	# Главная страница (чат)
	path("", chat_view, name="chat_list"),

	# Регистрация
	path("register/", register_view, name="register"),

	# Профиль пользователя
	path(
		"profile/",
		profile_view,
		name="profile",
	),
    
	# Заполнение профиля после регистрации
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
	path("logout/", logout_view, name="logout"),

	path(
	"settings/update/",
	update_settings_view,
	name="update_settings",
),
]