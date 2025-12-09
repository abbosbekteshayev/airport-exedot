from django.conf import settings
from django.db import models
from safedelete.models import SafeDeleteModel, SOFT_DELETE_CASCADE

from core.middlewares.current_user import get_current_user


class TimestampedModel(models.Model):
    """Basic timestamped model"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class AuditedModel(TimestampedModel):
    """Model with user audit tracking"""
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(app_label)s_%(class)s_created',
        help_text="User who created the record"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(app_label)s_%(class)s_updated',
        help_text="User who last updated the record"
    )

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        current_user = get_current_user()

        if current_user and current_user.is_authenticated:
            if not self.pk:
                self.created_by = current_user

            # Always update updated_by (except when specifically excluded)
            update_fields = kwargs.get('update_fields')
            if update_fields is None or 'updated_by' in update_fields:
                self.updated_by = current_user

                # Add updated_by to update_fields if it's specified
                if update_fields is not None and 'updated_by' not in update_fields:
                    kwargs['update_fields'] = list(update_fields) + ['updated_by']

        super().save(*args, **kwargs)


class SoftDeleteModel(SafeDeleteModel):
    _safedelete_policy = SOFT_DELETE_CASCADE
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='%(app_label)s_%(class)s_deleted',
        help_text="User who soft deleted the record"
    )

    class Meta:
        abstract = True

    def delete(self, force_policy=None, **kwargs):
        self.set_deleted_by()
        return self._delete(force_policy, **kwargs)

    def set_deleted_by(self):
        current_user = get_current_user()
        if current_user and current_user.is_authenticated:
            self.deleted_by = current_user

        return self.save(update_fields=['deleted_by'])


class FullAuditedModel(AuditedModel, SoftDeleteModel):
    """Complete model with timestamps, user tracking, and soft delete"""

    class Meta:
        abstract = True
