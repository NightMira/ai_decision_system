# api/v1/ai/views.py
"""
API Views для AI-модуля.

Назначение:
- Основные эндпоинты для генерации ответов от моделей.
- Прямое взаимодействие с AIClient.

Используется:
- Клиентами (PWA, мобильные приложения).
- В будущем будет интегрировано с chats/ модулем.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication

from api.v1.ai.serializers import AIRequestSerializer
from api.v1.ai.services import get_ai_client
from api.v1.ai.exceptions import AIGenerationError


class AIChatView(APIView):
    """
    Основной эндпоинт для общения с AI.
    POST /api/v1/ai/chat/
    """
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    async def post(self, request):
        serializer = AIRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "status": "error",
                "message": "Invalid data",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        prompt = serializer.validated_data['prompt']
        chat_id = serializer.validated_data.get('chat_id')

        try:
            client = get_ai_client()

            # Пока простая генерация без полного контекста (будет расширено)
            answer, processing_time = await client.generate_response(
                prompt=prompt,
                system_prompt=None,  # можно передать из настроек
            )

            return Response({
                "status": "success",
                "data": {
                    "content": answer,
                    "processing_time": processing_time,
                    "model": client.get_model_name(),
                    "chat_id": chat_id
                }
            })

        except AIGenerationError as e:
            return Response({
                "status": "error",
                "message": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)