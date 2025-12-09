from threading import local
from django.contrib.auth.models import AnonymousUser
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
import logging

logger = logging.getLogger(__name__)

_thread_locals = local()


def get_current_user():
    """Get current authenticated user from thread local storage"""
    return getattr(_thread_locals, 'user', None)


def set_current_user(user):
    """Set current user in thread local storage"""
    _thread_locals.user = user


class CurrentUserMiddleware(MiddlewareMixin):
    """
    Responsibilities:
    1. Authenticate user via JWT token
    2. Set authenticated user in thread-local storage
    3. Make user globally accessible via get_current_user()
    """

    def process_request(self, request):
        user = None

        # Check if user already authenticated by Django SessionAuthentication
        if hasattr(request, 'user') and request.user.is_authenticated:
            user = request.user
        else:
            # Try JWT authentication
            user = self._authenticate_jwt(request)

        set_current_user(user)

        return None

    @staticmethod
    def _authenticate_jwt(request):
        """Authenticate user using JWT token"""
        jwt_authenticator = JWTAuthentication()

        try:
            auth_result = jwt_authenticator.authenticate(request)

            if auth_result is not None:
                user, token = auth_result
                request.user = user
                return user
            else:
                # No token provided
                return AnonymousUser()

        except InvalidToken as e:
            logger.warning(f"Invalid JWT token: {str(e)}")
            return AnonymousUser()
        except TokenError as e:
            logger.warning(f"JWT token error: {str(e)}")
            return AnonymousUser()
        except Exception as e:
            logger.error(f"Unexpected error in JWT authentication: {str(e)}")
            return AnonymousUser()

    def process_response(self, request, response):
        """Clean up thread local storage after request"""
        set_current_user(None)
        return response

    def process_exception(self, request, exception):
        """Clean up thread local storage on exception"""
        set_current_user(None)
        return None