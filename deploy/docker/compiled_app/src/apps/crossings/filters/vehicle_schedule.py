from django_filters import rest_framework as filters

from apps.crossings.models.vehicle_schedule import VehicleSchedule
from core.utils.constants import VehicleDirections


class VehicleScheduleFilter(filters.FilterSet):
    """Filter for vehicle schedules"""
    vehicle_number = filters.CharFilter(
        field_name='vehicle_number',
        lookup_expr='icontains'
    )
    direction = filters.ChoiceFilter(
        field_name='direction',
        choices=VehicleDirections.CHOICES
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
        model = VehicleSchedule
        fields = [
            'vehicle_number',
            'direction',
            'departure_city',
            'destination_city',
            'checkpoint',
            'scheduled_arrival_from',
            'scheduled_arrival_to',
            'is_active',
        ]
