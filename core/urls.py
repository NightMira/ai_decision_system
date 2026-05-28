from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import (
	chat_view,
	feedback_view,
	logout_view,
	profile_edit_view,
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
    
	# Редактирование профиля
	path(
		"profile/edit/",
		profile_edit_view,
		name="profile_edit",
	),
    
	path("feedback/", feedback_view, name="feedback"),
    
	# Вход
	path(
		"login/",
		LoginView.as_view(
			template_name="auth/login.html",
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