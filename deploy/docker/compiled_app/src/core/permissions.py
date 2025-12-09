from rest_framework.permissions import BasePermission
from rest_framework.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _

from core.utils.constants import UserTypes


class HasCheckpointAccess(BasePermission):
    """
    Verifies that the authenticated user has access to the checkpoint
    specified in the request header.

    Header required: X-Checkpoint-ID
    """

    def has_permission(self, request, view):  # TODO: later add logic for other user types
        # Anonymous users don't have checkpoint access
        if not request.user or not request.user.is_authenticated:
            return False

        checkpoint = view.get_checkpoint()

        if not checkpoint:
            raise PermissionDenied(
                detail=_("Checkpoint not specified. Please select a checkpoint.")
            )

        return True

