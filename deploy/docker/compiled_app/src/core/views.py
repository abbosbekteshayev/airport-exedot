import logging

from rest_framework import status, generics, views
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from apps.checkpoints.exceptions import CheckpointAccessDenied
from apps.checkpoints.models import BorderCheckPoint
from core.exceptions.base import ValidationException
from core.responses import StandardResponse, ErrorCodes
from core.utils.constants import CrossingDirections

logger = logging.getLogger(__name__)


class ModelNameMixin:
    def get_model_name(self):
        if hasattr(self, 'model') and self.model:
            return self.model._meta.verbose_name.title()
        elif hasattr(self, 'queryset') and self.queryset is not None:
            return self.queryset.model._meta.verbose_name.title()
        return "Object"


class BaseAPIView(StandardResponse, views.APIView, ModelNameMixin):
    CHECKPOINT_HEADER = 'HTTP_CHECKPOINT_ID'
    DIRECTION_HEADER = 'HTTP_DIRECTION'


    def handle_exception(self, exc):
        """Custom exception handling with logging"""
        view_name = self.__class__.__name__

        if isinstance(exc, ValidationError):
            logger.warning(f"Validation error in {view_name}: {exc}")
        else:
            logger.error(f"Error in {view_name}: {exc}", exc_info=True)

        return super().handle_exception(exc)

    def get_direction(self) -> str:
        """
        Returns the crossing direction ('entry' or 'exit') from request headers.
        """
        direction = self.request.META.get(self.DIRECTION_HEADER)
        if not direction:
            raise ValidationException(
                errors={'direction': 'Missing Direction header.'},
                code=ErrorCodes.MISSING_DIRECTION
            )

        direction = direction.lower()
        if direction not in CrossingDirections.LIST:
            raise ValidationException(
                errors={'direction': 'Invalid direction. Must be "entry" or "exit".'},
                code=ErrorCodes.INVALID_DIRECTION
            )

        return direction


    def get_checkpoint(self):
        """
        Retrieve and validate the current checkpoint from headers.
        """
        request = self.request
        user = request.user

        checkpoint_id = request.META.get(self.CHECKPOINT_HEADER)
        if not checkpoint_id:
            raise ValidationException(
                errors={'checkpoint': 'Missing Checkpoint-Id header.'},
                code=ErrorCodes.MISSING_CHECKPOINT,
            )

        try:
            checkpoint_id = int(checkpoint_id)
        except (ValueError, TypeError):
            raise ValidationException(
                errors={'checkpoint': 'Invalid checkpoint ID format.'},
                code=ErrorCodes.MISSING_CHECKPOINT,
            )

        checkpoint = BorderCheckPoint.objects.active().filter(
            id=checkpoint_id,
        ).first()

        if not checkpoint:
            raise ValidationException(
                errors={'checkpoint': 'Checkpoint not found or inactive.'},
                code=ErrorCodes.CHECKPOINT_NOT_FOUND,
                status_code=404
            )

        if not hasattr(user, 'checkpoints') or not user.checkpoints.filter(id=checkpoint_id).exists():
            raise CheckpointAccessDenied(
                message="You don't have access to this checkpoint.",
            )

        request.checkpoint = checkpoint
        return checkpoint


class BaseCreateAPIView(BaseAPIView, generics.CreateAPIView):

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        self.perform_create(serializer)

        return self.success(
            data=serializer.data,
            message=f"{self.get_model_name()} created successfully",
            status_code=status.HTTP_201_CREATED,
        )


class BaseListAPIView(BaseAPIView, generics.ListAPIView):

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            paginator = self.paginator

            # Handle different pagination types
            from rest_framework.pagination import CursorPagination, BasePagination
            from core.paginations import MessageKeysetPagination

            if isinstance(paginator, MessageKeysetPagination):
                # Custom keyset pagination - return response directly
                return paginator.get_paginated_response(serializer.data)
            elif isinstance(paginator, CursorPagination):
                # CursorPagination doesn't have count/page numbers (by design for performance)
                pagination_info = {
                    'next': paginator.get_next_link(),
                    'previous': paginator.get_previous_link(),
                    'page_size': paginator.page_size,
                }
            else:
                # PageNumberPagination
                pagination_info = {
                    'count': paginator.page.paginator.count,
                    'next': paginator.get_next_link(),
                    'previous': paginator.get_previous_link(),
                    'page_size': paginator.page_size,
                    'total_pages': paginator.page.paginator.num_pages,
                    'current_page': paginator.page.number
                }

            return self.paginated_success(
                data=serializer.data,
                pagination_info=pagination_info,
                message=f"{self.get_model_name()} list retrieved successfully",
                status_code=status.HTTP_200_OK
            )

        serializer = self.get_serializer(queryset, many=True)
        return self.success(
            data=serializer.data,
            message=f"{self.get_model_name()} list retrieved successfully",
            status_code=status.HTTP_200_OK
        )


class BaseRetrieveAPIView(BaseAPIView, generics.RetrieveAPIView):

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)

        return self.success(
            data=serializer.data,
            message=f"{self.get_model_name()} retrieved successfully",
            status_code=status.HTTP_200_OK
        )


class BaseUpdateAPIView(BaseAPIView, generics.UpdateAPIView):

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        self.perform_update(serializer)

        if getattr(instance, '_prefetched_objects_cache', None):
            instance._prefetched_objects_cache = {}

        action = "partially updated" if partial else "updated"
        return self.success(
            data=serializer.data,
            message=f"{self.get_model_name()} {action} successfully",
            status_code=status.HTTP_200_OK
        )


class BaseDestroyAPIView(BaseAPIView, generics.DestroyAPIView):

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        model_name = self.get_model_name()

        self.perform_destroy(instance)

        return self.success(
            data=None,
            message=f"{model_name} deleted successfully",
            status_code=status.HTTP_200_OK
        )


class BaseModelViewSet(
    BaseCreateAPIView,
    BaseListAPIView,
    BaseRetrieveAPIView,
    BaseUpdateAPIView,
    BaseDestroyAPIView,
    viewsets.GenericViewSet
):
    """
    A base viewset that provides default CRUD operations with common functionality.
    """
    pass


class BaseReadOnlyModelViewSet(
    BaseListAPIView,
    BaseRetrieveAPIView,
    viewsets.GenericViewSet
):
    pass