# core/views/__init__.py
from .auth_views import register_view, logout_view, login_view
from .chat_views import chat_view
from .profile_views import profile_view, profile_edit_view
from .settings_views import settings_view
from .info_views import about_view, help_view, feedback_view

__all__ = [
	'register_view',
	'login_view',
	'logout_view',
	'chat_view',
	'profile_view',
	'profile_edit_view',
	'settings_view',
	'about_view',
	'help_view', 
	'feedback_view',
]