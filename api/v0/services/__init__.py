# api/v1/services/__init__.py
"""
Инициализация сервисного слоя с Dependency Injection.
"""

from api.v0.services.providers import OllamaClient
from api.v0.services.repositories import ChatRepository, MessageRepository
from api.v0.services.builders import ContextBuilder
from api.v0.services.generators import ResponseGenerator, TitleGenerator
from api.v0.services.orchestrators import MessageOrchestrator
# from api.v1.services.feedback_service import FeedbackService
from api.v0.services.notification_service import NotificationService


# ==================== Настройка зависимостей ====================

# 1. AI провайдер
ai_client = OllamaClient()

# 2. Репозитории
chat_repository = ChatRepository()
message_repository = MessageRepository()

# 3. Билдеры
context_builder = ContextBuilder(max_messages=14)

# 4. Генераторы
response_generator = ResponseGenerator(
    ai_client=ai_client,
    context_builder=context_builder
)
title_generator = TitleGenerator(ai_client=ai_client)

# 5. Оркестратор (главный сервис)
message_orchestrator = MessageOrchestrator(
    chat_repository=chat_repository,
    message_repository=message_repository,
    response_generator=response_generator,
    title_generator=title_generator
)

# 6. Другие сервисы
# feedback_service = FeedbackService()
notification_service = NotificationService()


# ==================== Экспорты ====================

__all__ = [
    # Основной оркестратор (главный вход)
    'message_orchestrator',
    
    # Другие сервисы
    # 'feedback_service',
    'notification_service',
    
    # Для тестов и расширения
    'ai_client',
    'chat_repository',
    'message_repository',
    'context_builder',
    'response_generator',
    'title_generator',
    
    # Классы
    'OllamaClient',
    'MessageOrchestrator',
    'ChatRepository',
    'MessageRepository',
    'ResponseGenerator',
    'TitleGenerator',
]