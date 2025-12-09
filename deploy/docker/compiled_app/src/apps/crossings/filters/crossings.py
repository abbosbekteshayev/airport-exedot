from django.utils.translation import gettext_lazy as _
from django_filters import rest_framework as filters

from apps.crossings.models import BorderCrossingForm
from core.exceptions.base import ValidationException


class PersonCrossingHistoryFilter(filters.FilterSet):
    """
    FilterSet for filtering border crossing history records.

    Supports filtering by person identifiers and crossing attributes.
    At least one person identifier (person_id, pin, or document_number) is required.
    """

    # Person identifier filters (at least one required)
    person_id = filters.UUIDFilter(
        field_name='person__person_id',
        label=_('Person UUID')
    )
    pin = filters.CharFilter(
        field_name='person__pin',
        lookup_expr='iexact',
        label=_('Personal Identification Number')
    )
    document_number = filters.CharFilter(
        field_name='person__document_number',
        lookup_expr='iexact',
        label=_('Document Number')
    )

    # Crossing attribute filters
    direction = filters.CharFilter(
        label=_('Crossing Direction')
    )
    date_to = filters.DateFilter(
        field_name='processing_date',
        lookup_expr='lte',
        label=_('Processing Date To')
    )
    date_from = filters.DateFilter(
        field_name='processing_date',
        lookup_expr='gte',
        label=_('Processing Date From')
    )

    class Meta:
        model = BorderCrossingForm
        fields = [
            'person_id',
            'pin',
            'document_number',
            'direction',
            'date_to',
            'date_from',
        ]

    def filter_queryset(self, queryset):
        """
        Override to add custom validation before filtering.
        Ensures at least one person identifier is provided.
        """
        params = self.data

        # Check if at least one person identifier is provided
        has_person_identifier = any([
            params.get('person_id'),
            params.get('pin'),
            params.get('document_number')
        ])

        if not has_person_identifier:
            raise ValidationException(
                errors={
                    'non_field_errors': [
                        _('At least one identifier must be provided: person_id, pin, or document_number')
                    ]
                }
            )

        return super().filter_queryset(queryset)
