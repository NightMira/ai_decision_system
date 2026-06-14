# api/v1/services/exceptions.py
"""
Кастомные исключения для сервисного слоя.
"""

class ServiceError(Exception):
    """Базовое исключение для всех сервисных ошибок"""
    pass


class AIClientError(ServiceError):
    """Ошибка при работе с AI клиентом"""
    pass


class ContextBuilderError(ServiceError):
    """Ошибка при построении контекста"""
    pass


class MessageError(ServiceError):
    """Ошибка при работе с сообщениями"""
    pass


class ChatNotFoundError(MessageError):
    """Чат не найден"""
    pass


class PermissionDeniedError(MessageError):
    """Нет прав на выполнение операции"""
    pass


class EmptyPromptError(MessageError):
    """Пустой промпт"""
    pass


class FeedbackError(ServiceError):
    """Ошибка при работе с обратной связью"""
    pass


class NotificationError(ServiceError):
    """Ошибка при отправке уведомлений"""
    pass


# ==================== Настройки пользователя ====================

class SettingsError(ServiceError):
    """Ошибка при работе с настройками"""
    pass


class InvalidThemeError(SettingsError):
    """Неверное значение темы"""
    pass


class InvalidLanguageError(SettingsError):
    """Неверное значение языка"""
    pass


class UserNotFoundError(SettingsError):
    """Пользователь не найден"""
    pass