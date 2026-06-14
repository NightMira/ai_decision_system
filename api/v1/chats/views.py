# api/v1/chats/views.py
"""
API Views для управления чатами.

Назначение:
- CRUD операции с чатами пользователя.
- Получение списка чатов и детальной информации.
"""

from asgiref.sync import sync_to_async
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from api.v1.chats.serializers import ChatSerializer, ChatDetailSerializer
from api.v1.chats.services import get_chat_service, get_message_orchestrator
from core.models import Chat


class ChatListView(APIView):
	"""Список чатов пользователя + создание нового"""
	permission_classes = [IsAuthenticated]
	authentication_classes = [JWTAuthentication]

	def get(self, request):
		chats = Chat.objects.filter(user=request.user).order_by('-is_pinned', '-updated_at')
		serializer = ChatSerializer(chats, many=True)
		return Response({
			"status": "success",
			"data": serializer.data
		})

	def post(self, request):
		"""Создать новый чат"""
		title = request.data.get('title', 'Новый чат')
		service = get_chat_service()
		chat = service.create_chat(request.user, title)

		serializer = ChatSerializer(chat)
		return Response({
			"status": "success",
			"message": "Chat created successfully",
			"data": serializer.data
		}, status=status.HTTP_201_CREATED)


class ChatDetailView(APIView):
	"""Детальная информация о чате"""
	permission_classes = [IsAuthenticated]
	authentication_classes = [JWTAuthentication]

	async def get(self, request, chat_id):
		try:
			chat = await sync_to_async(Chat.objects.get)(id=chat_id, user=request.user)
		except Chat.DoesNotExist:
			return Response({
				"status": "error",
				"message": "Chat not found"
			}, status=status.HTTP_404_NOT_FOUND)

		serializer = ChatDetailSerializer(chat)
		return Response({
			"status": "success",
			"data": serializer.data
		})

	async def post(self, request, chat_id=None):
		prompt = request.data.get('prompt')
		orchestrator = get_message_orchestrator()
		
		user_request, ai_response, chat = await orchestrator.send_message(
			user=request.user,
			chat_id=chat_id,
			prompt=prompt
		)


class ChatPinView(APIView):
	"""Закрепление/открепление чата"""
	permission_classes = [IsAuthenticated]
	authentication_classes = [JWTAuthentication]

	def post(self, request, chat_id):
		try:
			chat = Chat.objects.get(id=chat_id, user=request.user)
		except Chat.DoesNotExist:
			return Response({
				"status": "error",
				"message": "Chat not found"
			}, status=status.HTTP_404_NOT_FOUND)

		service = get_chat_service()
		is_pinned = service.toggle_pin(chat)

		return Response({
			"status": "success",
			"data": {"is_pinned": is_pinned}
		})