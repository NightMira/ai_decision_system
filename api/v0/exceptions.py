# api/v1/exceptions.py
"""
Custom exceptions for API v1.
"""

from rest_framework.response import Response
from rest_framework import status


class APIException(Exception):
    """Base exception for API v1"""
    pass


class ValidationError(APIException):
    """Validation error"""
    pass


class NotFoundError(APIException):
    """Resource not found"""
    pass


class PermissionDeniedError(APIException):
    """Permission denied"""
    pass


class ConflictError(APIException):
    """Resource conflict"""
    pass


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF.
    """
    from rest_framework.views import exception_handler
    # Call DRF's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Add custom error format
        response.data = {
            'status': 'error',
            'message': response.data.get('detail', str(exc)),
            'errors': response.data if 'detail' not in response.data else None
        }
    
    return response