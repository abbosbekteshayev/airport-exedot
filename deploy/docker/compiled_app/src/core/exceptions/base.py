from typing import Optional, Dict, Any, Union


class BaseAppException(Exception):
    """
    Base exception for all application exceptions.
    Matches your API response format.
    """
    default_message = "An error occurred"
    default_code = "error"
    status_code = 400

    def __init__(
            self,
            message: Optional[str] = None,
            errors: Optional[Dict[str, Any]] = None,
            code: Optional[Union[str, int]] = None,
        status_code: Optional[int] = None
    ):
        """
            message: Human-readable error message
            errors: Dictionary of field-specific errors
            code: Error code for programmatic handling
            status_code: HTTP status code
        """
        self.message = message or self.default_message
        self.errors = errors or {}
        self.code = code or self.default_code
        if status_code:
            self.status_code = status_code

        super().__init__(self.message)


class ValidationException(BaseAppException):
    default_message = "Validation failed"
    default_code = "validation_error"
    status_code = 400


class ServiceUnavailableException(BaseAppException):
    default_message = "Service unavailable"
    default_code = "service_unavailable"
    status_code = 503