import time
import logging
import json
from django.utils.deprecation import MiddlewareMixin
from django.urls import resolve

logger = logging.getLogger('django.request')


class APILoggingMiddleware(MiddlewareMixin):
    """
    Middleware для логирования всех API запросов с метриками:
    - HTTP метод
    - URL путь
    - Статус код ответа
    - Время выполнения запроса
    - Размер ответа
    - Пользователь (если аутентифицирован)
    """
    
    def process_request(self, request):
        """Сохраняем время начала запроса"""
        request._start_time = time.time()
        return None

    def process_response(self, request, response):
        """Логируем информацию о запросе после обработки"""
        if not hasattr(request, '_start_time'):
            return response

        # Вычисляем время выполнения
        duration = time.time() - request._start_time

        # Получаем информацию о маршруте
        try:
            resolver_match = resolve(request.path)
            view_name = resolver_match.view_name if resolver_match else 'unknown'
            url_name = resolver_match.url_name if resolver_match else None
        except:
            view_name = 'unknown'
            url_name = None

        # Получаем информацию о пользователе
        user_info = None
        if hasattr(request, 'user') and request.user.is_authenticated:
            user_info = {
                'id': request.user.id,
                'username': getattr(request.user, 'username', None),
                'email': getattr(request.user, 'email', None),
            }

        # Получаем размер ответа
        response_size = len(response.content) if hasattr(response, 'content') else 0

        # Формируем данные для логирования
        log_data = {
            'method': request.method,
            'path': request.path,
            'query_string': request.META.get('QUERY_STRING', ''),
            'status_code': response.status_code,
            'duration_ms': round(duration * 1000, 2),
            'response_size_bytes': response_size,
            'view_name': view_name,
            'url_name': url_name,
            'user': user_info,
            'remote_addr': request.META.get('REMOTE_ADDR', ''),
            'user_agent': request.META.get('HTTP_USER_AGENT', '')[:200],  # Ограничиваем длину
        }

        # Добавляем заголовки если это API запрос
        if request.path.startswith('/api/'):
            log_data['api'] = True
            # Логируем специальные заголовки для API
            checkpoint_id = request.META.get('HTTP_CHECKPOINT_ID')
            direction = request.META.get('HTTP_DIRECTION')
            if checkpoint_id:
                log_data['checkpoint_id'] = checkpoint_id
            if direction:
                log_data['direction'] = direction

        # Логируем в зависимости от статус кода
        if response.status_code >= 500:
            logger.error(
                f"API Request: {request.method} {request.path} - {response.status_code}",
                extra=log_data
            )
        elif response.status_code >= 400:
            logger.warning(
                f"API Request: {request.method} {request.path} - {response.status_code}",
                extra=log_data
            )
        else:
            logger.info(
                f"API Request: {request.method} {request.path} - {response.status_code}",
                extra=log_data
            )

        return response

    def process_exception(self, request, exception):
        """Логируем исключения"""
        duration = time.time() - getattr(request, '_start_time', time.time())
        
        log_data = {
            'method': request.method,
            'path': request.path,
            'exception': str(exception),
            'exception_type': type(exception).__name__,
            'duration_ms': round(duration * 1000, 2),
        }
        
        logger.error(
            f"API Exception: {request.method} {request.path}",
            extra=log_data,
            exc_info=True
        )
        return None

