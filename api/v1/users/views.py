# api/v1/users/views.py
"""
API Views для работы с профилем и настройками пользователя.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from api.v1.users.serializers import UserProfileSerializer, UserSettingsUpdateSerializer
from api.v1.users.services import get_user_service
from api.v1.common.responses import APIResponse


class UserProfileView(APIView):
    """Получение и обновление профиля пользователя"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        service = get_user_service()
        profile_data = service.get_user_profile(request.user)
        return APIResponse.success(profile_data)

    def patch(self, request):
        # Обновление профиля будет реализовано позже
        return APIResponse.error("Profile update not implemented yet", status.HTTP_501_NOT_IMPLEMENTED)


class UserSettingsView(APIView):
    """Управление настройками пользователя (тема, язык)"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        service = get_user_service()
        data = service.get_user_profile(request.user)
        return APIResponse.success({
            "settings": data.get("settings", {})
        })

    def put(self, request):
        serializer = UserSettingsUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error("Invalid settings data", status.HTTP_400_BAD_REQUEST)

        service = get_user_service()
        updated = service.update_settings(
            request.user,
            theme=serializer.validated_data.get('theme'),
            language=serializer.validated_data.get('language')
        )

        return APIResponse.success(updated, message="Settings updated successfully")