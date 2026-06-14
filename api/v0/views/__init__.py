# api/v1/views/__init__.py
"""
API views initialization.
Export all view classes for easy importing.
"""

# Chat views
from api.v0.views.chat_views import (
    ChatListView,
    ChatDetailView,
    ChatPinView,
)

# Message views
from api.v0.views.message_views import (
    MessageListView,
    MessageEditView,
    MessageRegenerateView,
    MessageFeedbackView,
)

# Search views
from api.v0.views.search_views import (
    GlobalSearchView,
)

# User views
from api.v0.views.user_views import (
    UserThemeView,
    UserLanguageView,
    UserSettingsView,
    UserProfileView,
)

# Auth views (если есть)
# from api.v1.views.auth_views import (
#     LoginView,
#     LogoutView,
#     RegisterView,
#     TokenRefreshView,
# )

__all__ = [
    # Chat
    'ChatListView',
    'ChatDetailView',
    'ChatPinView',
    
    # Messages
    'MessageListView',
    'MessageEditView',
    'MessageRegenerateView',
    'MessageFeedbackView',
    
    # Search
    'GlobalSearchView',
    
    # User
    'UserThemeView',
    'UserLanguageView',
    'UserSettingsView',
    'UserProfileView',
    
    # Auth (раскомментировать когда будут созданы)
    # 'LoginView',
    # 'LogoutView',
    # 'RegisterView',
    # 'TokenRefreshView',
]