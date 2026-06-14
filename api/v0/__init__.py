# api/v1/__init__.py
"""
API v1 - главный источник правды для всех клиентов.
Содержит бизнес-логику, сервисный слой и API endpoints.
"""

from api.v0.exceptions import APIException

__all__ = ['APIException']