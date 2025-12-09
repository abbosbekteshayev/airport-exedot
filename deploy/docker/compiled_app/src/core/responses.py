from typing import Any, Dict, List, Union

from rest_framework import status
from rest_framework.response import Response


class StandardResponse:
    """
    Standardized response structure for the entire project
    SUCCESS RESPONSE:
    {
        "success": true,
        "status_code": 200,
        "message": "Data retrieved successfully",
        "data": [
            {"id": 1, "name": "Admin Role"},
            {"id": 2, "name": "User Role"}
        ],
        "meta": {
            "pagination": {
                "count": 25,
                "next": "http://api.example.com/roles/?page=2",
                "previous": null,
                "page_size": 20,
                "total_pages": 2,
                "current_page": 1
            }
        },
    }

    ERROR RESPONSE:
    {
        "success": false,
        "status_code": 400,
        "message": "Validation failed",
        "error_code": "VAL_001",
        "errors": {
            "name": ["This field is required."],
            "email": ["Enter a valid email address."]
        },
    }

    BUSINESS LOGIC ERROR:
    {
        "success": false,
        "status_code": 403,
        "message": "Cannot delete role with active users",
        "error_code": "BUS_003",
    }
    """

    @staticmethod
    def success(
            data: Any = None,
            message: str = None,
            status_code: int = status.HTTP_200_OK,
            meta: Dict = None,
    ) -> Response:
        """
        Standard success response format
        """
        response_data = {
            "success": True,
            "status_code": status_code,
            "message": message or "Operation completed successfully",
            "data": data,
            "meta": meta or {},
        }

        # Remove None values to keep response clean
        response_data = {k: v for k, v in response_data.items() if v is not None}

        return Response(response_data, status=status_code)

    @staticmethod
    def error(
            message: str,
            status_code: int = status.HTTP_400_BAD_REQUEST,
            errors: Union[Dict, List, str] = None,
            error_code: str = None,
            data: Any = None,
    ) -> Response:
        """
        Standard error response format
        """
        response_data = {
            "success": False,
            "status_code": status_code,
            "message": message,
            "error_code": error_code,
            "errors": errors,
            "data": data,
        }

        # Remove None values to keep response clean
        response_data = {k: v for k, v in response_data.items() if v is not None}

        return Response(response_data, status=status_code)

    @staticmethod
    def paginated_success(
            data: List,
            pagination_info: Dict,
            message: str = None,
            status_code: int = status.HTTP_200_OK,
    ) -> Response:
        """
        Standard paginated success response
        """
        meta = {
            "pagination": {
                "count": pagination_info.get('count'),
                "next": pagination_info.get('next'),
                "previous": pagination_info.get('previous'),
                "page_size": pagination_info.get('page_size'),
                "total_pages": pagination_info.get('total_pages'),
                "current_page": pagination_info.get('current_page')
            }
        }

        return StandardResponse.success(
            data=data,
            message=message or "Data retrieved successfully",
            status_code=status_code,
            meta=meta,
        )


class ErrorCodes:
    """
    Centralized error codes for the application (readable version)
    """

    # Authentication & Authorization
    AUTHENTICATION_FAILED = "authentication_failed"
    PERMISSION_DENIED = "permission_denied"
    TOKEN_EXPIRED = "token_expired"
    INVALID_CREDENTIALS = "invalid_credentials"
    INVALID_TOKEN = "invalid_token"
    INVALID_REFRESH_TOKEN = "invalid_refresh_token"
    USER_NOT_FOUND = "user_not_found"

    # Validation Errors
    VALIDATION_ERROR = "validation_error"
    REQUIRED_FIELD_MISSING = "required_field_missing"
    INVALID_FORMAT = "invalid_format"
    DUPLICATE_ENTRY = "duplicate_entry"

    # Resource Errors
    RESOURCE_NOT_FOUND = "resource_not_found"
    RESOURCE_ALREADY_EXISTS = "resource_already_exists"
    RESOURCE_CONFLICT = "resource_conflict"
    RESOURCE_LOCKED = "resource_locked"

    # Business Logic Errors
    BUSINESS_LOGIC_ERROR = "business_logic_error"
    INSUFFICIENT_PRIVILEGES = "insufficient_privileges"
    OPERATION_NOT_ALLOWED = "operation_not_allowed"
    QUOTA_EXCEEDED = "quota_exceeded"
    MISSING_DIRECTION = "missing_direction"
    INVALID_DIRECTION = "invalid_direction"

    # Checkpoint Errors
    CHECKPOINT_NOT_FOUND = "checkpoint_not_found"
    MISSING_CHECKPOINT = "missing_checkpoint"

    # System Errors
    INTERNAL_SERVER_ERROR = "internal_server_error"
    DATABASE_ERROR = "database_error"
    EXTERNAL_SERVICE_ERROR = "external_service_error"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"

    # MyID Errors
    MYID_FACE_NOT_FOUND = "myid_face_not_found"
    MYID_IMAGE_QUALITY_ERROR = "myid_image_quality_error"
    MYID_MULTIPLE_FACES = "myid_multiple_faces"
    MYID_INVALID_IMAGE_FORMAT = "myid_invalid_image_format"
    MYID_SERVICE_UNAVAILABLE = "myid_service_unavailable"
    MYID_PROCESSING_ERROR = "myid_processing_error"
    MYID_QUOTA_EXCEEDED = "myid_quota_exceeded"
    MYID_CLIENT_BLOCKED = "myid_client_blocked"
    MYID_TIMEOUT = "myid_timeout"
    MYID_AUTHENTICATION_ERROR = "myid_authentication_error"



