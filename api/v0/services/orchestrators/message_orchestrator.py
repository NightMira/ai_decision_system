# api/v1/services/orchestrators/message_orchestrator.py
"""
Главный оркестратор для работы с сообщениями.
Координирует работу репозиториев, генераторов и других сервисов.
"""

import logging
from typing import Tuple, Optional

from django.contrib.auth.models import User

from core.models import Chat, UserRequest, Response
from api.v0.services.repositories.chat_repository import ChatRepository
from api.v0.services.repositories.message_repository import MessageRepository
from api.v0.services.generators.response_generator import ResponseGenerator
from api.v0.services.generators.title_generator import TitleGenerator
from api.v0.services.exceptions import (
	MessageError, 
	ChatNotFoundError, 
	PermissionDeniedError,
	EmptyPromptError
)

logger = logging.getLogger(__name__)


class MessageOrchestrator:
	"""
	Оркестратор операций с сообщениями.
	Единая точка входа для всех операций, связанных с сообщениями.
	"""
	
	def __init__(
		self,
		chat_repository: ChatRepository,
		message_repository: MessageRepository,
		response_generator: ResponseGenerator,
		title_generator: Optional[TitleGenerator] = None
	):
		self.chat_repo = chat_repository
		self.message_repo = message_repository
		self.response_gen = response_generator
		self.title_gen = title_generator
	
	async def send_message(
		self,
		user: User,
		chat_id: Optional[int],
		prompt: str
	) -> Tuple[UserRequest, Response, Optional[Chat]]:
		"""
		Отправить новое сообщение.
		
		Returns:
			Tuple[UserRequest, Response, Optional[Chat]]: 
			(запрос пользователя, ответ модели, созданный чат (если был создан))
		"""
		# 1. Валидация
		if not prompt or not prompt.strip():
			raise EmptyPromptError("Prompt cannot be empty")
		
		# 2. Получаем или создаем чат
		chat = None
		created = False
		
		if chat_id:
			chat = await self.chat_repo.get_chat_by_id(chat_id, user)
			if not chat:
				raise ChatNotFoundError(f"Chat {chat_id} not found")
		else:
			chat = await self.chat_repo.create_chat(user)
			created = True
			logger.info(f"Created new chat {chat.id} for user {user.username}")
		
		# 3. Создаем запрос пользователя
		user_request = await self.message_repo.create_user_request(user, chat, prompt)
		
		try:
			# 4. Генерируем ответ
			answer, processing_time = await self.response_gen.generate(
				prompt=prompt,
				chat=chat
			)
			
			# 5. Сохраняем ответ
			response = await self.message_repo.create_response(
				user_request=user_request,
				answer=answer,
				processing_time=processing_time,
				model_name=self.response_gen.get_model_name()
			)
			
			# 6. Обновляем статус
			await self.message_repo.update_user_request_status(user_request, "COMPLETED")
			
			# 7. Генерируем название для нового чата (если нужно)
			if created and self.title_gen:
				new_title = await self.title_gen.generate_title(prompt, answer)
				if new_title:
					await self.chat_repo.update_chat_title(chat, new_title)
			
			logger.info(f"Message sent in chat {chat.id} by {user.username}")
			return user_request, response, chat if created else None
			
		except Exception as e:
			await self.message_repo.update_user_request_status(user_request, "ERROR")
			logger.error(f"Failed to send message: {e}")
			raise MessageError(f"Failed to generate response: {str(e)}")
	
	async def edit_message(
		self,
		user: User,
		message_id: int,
		new_prompt: str
	) -> Tuple[UserRequest, Response]:
		"""
		Редактировать сообщение и перегенерировать ответ.
		"""
		if not new_prompt or not new_prompt.strip():
			raise EmptyPromptError("New prompt cannot be empty")
		
		# 1. Получаем сообщение
		user_request = await self.message_repo.get_user_request_by_id(message_id, user)
		if not user_request:
			raise MessageError(f"Message {message_id} not found")
		
		chat = user_request.chat
		
		# 2. Обновляем текст
		await self.message_repo.update_user_request_text(user_request, new_prompt)
		await self.message_repo.update_user_request_status(user_request, "PROCESSING")
		
		try:
			# 3. Перегенерируем ответ
			answer, processing_time = await self.response_gen.generate(
				prompt=new_prompt,
				chat=chat
			)
			
			# 4. Обновляем или создаем ответ
			if hasattr(user_request, 'response') and user_request.response:
				self.message_repo.update_response(
					user_request.response, 
					answer, 
					processing_time
				)
				response = user_request.response
			else:
				response = await self.message_repo.create_response(
					user_request=user_request,
					answer=answer,
					processing_time=processing_time,
					model_name=self.response_gen.get_model_name()
				)
			
			# 5. Обновляем статус
			await self.message_repo.update_user_request_status(user_request, "COMPLETED")
			
			logger.info(f"Message {message_id} edited by {user.username}")
			return user_request, response
			
		except Exception as e:
			await self.message_repo.update_user_request_status(user_request, "ERROR")
			logger.error(f"Failed to edit message: {e}")
			raise MessageError(f"Failed to regenerate response: {str(e)}")
	
	async def regenerate_message(
		self,
		user: User,
		message_id: int
	) -> Response:
		"""
		Перегенерировать ответ на существующее сообщение.
		"""
		# 1. Получаем сообщение
		user_request = await self.message_repo.get_user_request_by_id(message_id, user)
		if not user_request:
			raise MessageError(f"Message {message_id} not found")
		
		chat = user_request.chat
		
		try:
			# 2. Перегенерируем ответ
			answer, processing_time = await self.response_gen.generate(
				prompt=user_request.text,
				chat=chat
			)
			
			# 3. Обновляем или создаем ответ
			if hasattr(user_request, 'response') and user_request.response:
				await self.message_repo.update_response(
					user_request.response,
					answer,
					processing_time
				)
				return user_request.response
			else:
				return await self.message_repo.create_response(
					user_request=user_request,
					answer=answer,
					processing_time=processing_time,
					model_name=self.response_gen.get_model_name()
				)
				
		except Exception as e:
			logger.error(f"Failed to regenerate message: {e}")
			raise MessageError(f"Failed to regenerate response: {str(e)}")