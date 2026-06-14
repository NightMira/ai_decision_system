# api/v1/sessions/views.py
"""
API Views для управления сессиями пользователей.

Назначение:
- Просмотр активных сессий.
- Завершение сессий (logout с конкретного устройства).
- Logout со всех устройств.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from api.v1.sessions.serializers import UserSessionSerializer
from api.v1.sessions.services import get_session_service
from api.v1.common.responses import APIResponse


class SessionListView(APIView):
    """Получить список активных сессий пользователя"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        service = get_session_service()
        sessions = service.get_user_sessions(request.user)
        serializer = UserSessionSerializer(sessions, many=True)

        return APIResponse.success({
            "sessions": serializer.data,
            "total": sessions.count()
        })


class SessionTerminateView(APIView):
    """Завершить конкретную сессию"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request, session_id):
        service = get_session_service()
        success = service.terminate_session(request.user, session_id)

        if success:
            return APIResponse.success(message="Session terminated successfully")
        else:
            return APIResponse.error("Session not found or already terminated", status.HTTP_404_NOT_FOUND)


class SessionTerminateAllView(APIView):
    """Завершить все сессии пользователя (кроме текущей)"""
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request):
        service = get_session_service()
        count = service.terminate_all_sessions(request.user)

        return APIResponse.success({
            "message": f"All other sessions terminated ({count} sessions)",
            "terminated_count": count
        })