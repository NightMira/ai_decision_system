# api/v1/views/message_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.shortcuts import get_object_or_404
from asgiref.sync import sync_to_async
from core.models import Chat, UserRequest as UserRequestModel, Response as ResponseModel, MessageReaction  
from api.v0.serializers import MessageSerializer, ResponseSerializer
from api.v0.services import message_orchestrator
from api.v0.services.exceptions import EmptyPromptError, ChatNotFoundError, MessageError
import logging

logger = logging.getLogger(__name__)


class MessageListView(APIView):
    """
    GET  /api/v1/chats/<chat_id>/messages/  — Получить сообщения чата
    POST /api/v1/chats/<chat_id>/messages/  — Отправить новое сообщение
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    async def get(self, request, chat_id):
        """Получить историю сообщений чата"""
        
        @sync_to_async
        def get_chat():
            return get_object_or_404(Chat, id=chat_id, user=request.user)
        
        chat = await get_chat()
        
        @sync_to_async
        def get_messages():
            user_requests = UserRequestModel.objects.filter(
                chat=chat
            ).select_related('response').order_by('created_at')
            
            messages = []
            for req in user_requests:
                messages.append({
                    "id": req.id,
                    "role": "user",
                    "content": req.text,
                    "created_at": req.created_at.isoformat()
                })
                if hasattr(req, 'response') and req.response:
                    messages.append({
                        "id": req.response.id,
                        "role": "assistant",
                        "content": req.response.recommendation,
                        "processing_time": req.response.processing_time,
                        "created_at": req.response.created_at.isoformat()
                    })
            return messages
        
        messages = await get_messages()
        
        return Response({
            "status": "success",
            "data": {
                "chat_id": chat.id,
                "chat_title": chat.title,
                "messages": messages
            }
        })

    async def post(self, request, chat_id):
        """Отправить новое сообщение"""
        prompt = request.data.get('prompt', '').strip()
        
        if not prompt:
            return Response({
                "status": "error",
                "message": "Prompt is required"
            }, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            user_request, response, created_chat = await message_orchestrator.send_message(
                user=request.user,
                chat_id=chat_id,
                prompt=prompt
            )
            
            return Response({
                "status": "success",
                "data": {
                    "user_message": MessageSerializer(user_request).data,
                    "assistant_message": ResponseSerializer(response).data,
                    "chat_created": bool(created_chat)
                }
            })
            
        except EmptyPromptError as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
            
        except ChatNotFoundError as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_404_NOT_FOUND)
            
        except MessageError as e:
            logger.error(f"Message error: {e}")
            return Response({
                "status": "error",
                "message": "Failed to generate response"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MessageEditView(APIView):
    """
    PATCH /api/v1/messages/<message_id>/ — Редактировать своё сообщение
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    async def patch(self, request, message_id):
        new_prompt = request.data.get('prompt', '').strip()

        if not new_prompt:
            return Response({
                "status": "error",
                "message": "New prompt is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Прямой вызов без async_to_sync
            user_request, response = await message_orchestrator.edit_message(
                user=request.user,
                message_id=message_id,
                new_prompt=new_prompt
            )

            # Возвращаем Response НЕ через await
            return Response({
                "status": "success",
                "message": "Message edited and regenerated successfully",
                "data": {
                    "user_message": MessageSerializer(user_request).data,
                    "assistant_message": ResponseSerializer(response).data
                }
            })

        except MessageError as e:
            logger.error(f"Edit message error: {e}")
            return Response({
                "status": "error",
                "message": "Failed to regenerate response after edit"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MessageRegenerateView(APIView):
    """
    POST /api/v1/messages/<message_id>/regenerate/ — Перегенерировать ответ
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    async def post(self, request, message_id):
        try:
            response = await message_orchestrator.regenerate_message(
                user=request.user,
                message_id=message_id
            )

            return Response({
                "status": "success",
                "data": ResponseSerializer(response).data
            })

        except MessageError as e:
            logger.error(f"Regenerate error: {e}")
            return Response({
                "status": "error",
                "message": "Failed to regenerate response"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class MessageFeedbackView(APIView):
    """
    POST /api/v1/messages/<message_id>/feedback/ — Лайк / Дизлайк
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    async def post(self, request, message_id):
        feedback_type = request.data.get('feedback')

        if feedback_type not in ['like', 'dislike']:
            return Response({
                "status": "error",
                "message": "Feedback must be 'like' or 'dislike'"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Получаем сообщение
            @sync_to_async
            def get_message():
                return get_object_or_404(UserRequestModel, id=message_id, user=request.user)
            
            user_request = await get_message()
            
            # Создаём или обновляем реакцию
            @sync_to_async
            def save_reaction():
                reaction, created = MessageReaction.objects.update_or_create(
                    user=request.user,
                    message=user_request,
                    defaults={'reaction': feedback_type}
                )
                return reaction, created
            
            reaction, created = await save_reaction()
            
            logger.info(f"User {request.user.username} {feedback_type}d message {message_id}")
            
            return Response({
                "status": "success",
                "message": f"Message {feedback_type}d successfully",
                "data": {
                    "reaction": reaction.reaction,
                    "message_id": message_id
                }
            })
            
        except Exception as e:
            logger.error(f"Feedback error: {e}")
            return Response({
                "status": "error",
                "message": "Failed to save feedback"
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)