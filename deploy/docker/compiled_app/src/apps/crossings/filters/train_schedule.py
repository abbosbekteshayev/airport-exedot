from django_filters import rest_framework as filters

from apps.crossings.models import TrainSchedule
from core.utils.constants import TrainDirections


class TrainScheduleFilter(filters.FilterSet):
    """Filter for train schedules"""
    train_number = filters.CharFilter(
        field_name='train_number',
        lookup_expr='icontains'
    )
    direction = filters.ChoiceFilter(
        field_name='direction',
        choices=TrainDirections.CHOICES
    )
    scheduled_arrival_from = filters.DateTimeFilter(
        field_name='scheduled_arrival_time',
        lookup_expr='gte'
    )
    scheduled_arrival_to = filters.DateTimeFilter(
        field_name='scheduled_arrival_time',
        lookup_expr='lte'
    )
    is_active = filters.BooleanFilter(field_name='is_active')

    class Meta:
        model = TrainSchedule
        fields = [
            'train_number',
            'direction',
            'departure_city',
            'destination_city',
            'transit_city',
            'checkpoint',
            'scheduled_arrival_from',
            'scheduled_arrival_to',
            'is_active',
        ]
