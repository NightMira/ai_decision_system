# api/v1/views/chat_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from api.v0.serializers import ChatSerializer, ChatDetailSerializer
from api.v0.services.repositories.chat_repository import ChatRepository
import logging

logger = logging.getLogger(__name__)

# Использовать репозиторий вместо прямых вызовов ORM
chat_repo = ChatRepository()


class ChatListView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        # Вместо: Chat.objects.filter(user=request.user)...
        chats = chat_repo.get_user_chats(request.user)
        serializer = ChatSerializer(chats, many=True)
        return Response({"status": "success", "data": serializer.data})

    def post(self, request):
        title = request.data.get('title', 'Новый чат')
        chat = chat_repo.create_chat(request.user, title)
        serializer = ChatSerializer(chat)
        return Response({
            "status": "success",
            "message": "Chat created successfully",
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)


class ChatDetailView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request, chat_id):
        chat = chat_repo.get_chat_by_id(chat_id, request.user)
        if not chat:
            return Response({
                "status": "error",
                "message": "Chat not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = ChatDetailSerializer(chat)
        return Response({"status": "success", "data": serializer.data})

    def patch(self, request, chat_id):
        chat = chat_repo.get_chat_by_id(chat_id, request.user)
        if not chat:
            return Response({
                "status": "error",
                "message": "Chat not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        new_title = request.data.get('title')
        if not new_title or len(new_title.strip()) < 1:
            return Response({
                "status": "error",
                "message": "Title is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        chat_repo.update_chat_title(chat, new_title)
        
        return Response({
            "status": "success",
            "message": "Chat renamed successfully",
            "data": {"title": chat.title}
        })

    def delete(self, request, chat_id):
        chat = chat_repo.get_chat_by_id(chat_id, request.user)
        if not chat:
            return Response({
                "status": "error",
                "message": "Chat not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        chat_title = chat.title
        chat_repo.delete_chat(chat)
        
        return Response({
            "status": "success",
            "message": f"Chat '{chat_title}' deleted successfully"
        })


class ChatPinView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def post(self, request, chat_id):
        chat = chat_repo.get_chat_by_id(chat_id, request.user)
        if not chat:
            return Response({
                "status": "error",
                "message": "Chat not found"
            }, status=status.HTTP_404_NOT_FOUND)
        
        is_pinned = chat_repo.toggle_pin(chat)
        
        return Response({
            "status": "success",
            "data": {"is_pinned": is_pinned}
        })