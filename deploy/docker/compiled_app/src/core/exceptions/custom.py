import logging

from rest_framework.exceptions import ValidationError, NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.views import exception_handler
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

from core.exceptions.base import BaseAppException
from core.responses import ErrorCodes

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns standardized error responses
    """
    request = context.get('request')

    response = exception_handler(exc, context)

    if response is not None:
        logger.error(f"API Error: {exc}", extra={
            'path': request.path if request else None,
            'method': request.method if request else None,
            'user': str(request.user) if request and hasattr(request, 'user') else None
        })

        custom_response_data = {
            "success": False,
            "status_code": response.status_code,
        }
        if isinstance(exc, ValidationError):
            custom_response_data.update({
                "message": "Validation failed",
                "error_code": ErrorCodes.VALIDATION_ERROR,
                "errors": response.data
            })
        elif isinstance(exc, NotFound):
            custom_response_data.update({
                "message": "Resource not found",
                "error_code": ErrorCodes.RESOURCE_NOT_FOUND,
                "errors": str(exc)
            })
        elif isinstance(exc, PermissionDenied):
            custom_response_data.update({
                "message": "Permission denied",
                "error_code": ErrorCodes.PERMISSION_DENIED,
                "errors": str(exc)
            })
        elif isinstance(exc, (TokenError, InvalidToken)):
            custom_response_data.update({
                'message': 'Authentication failed',
                'error_code': ErrorCodes.INVALID_TOKEN,
                'errors': {'token': [str(exc)]}
            })
        else:
            custom_response_data.update({
                "message": str(exc),
                "errors": response.data
            })

        response.data = custom_response_data

    if isinstance(exc, BaseAppException):
        response = Response(
            {
                "message": exc.message,
                "error_code": exc.code,
                "errors": exc.errors,
                "status_code": exc.status_code
            }, status=exc.status_code
        )
    return response
