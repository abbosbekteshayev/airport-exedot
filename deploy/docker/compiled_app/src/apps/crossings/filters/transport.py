from django_filters import rest_framework as filters

from apps.crossings.models import TransportCategory


class TransportCategoryFilter(filters.FilterSet):
    name = filters.CharFilter(field_name='translations__name', lookup_expr='icontains')
    description = filters.CharFilter(field_name='translations__description', lookup_expr='icontains')
    code = filters.CharFilter(field_name='code', lookup_expr='icontains')

    class Meta:
        model = TransportCategory
        fields = {
            'is_active': ['exact'],
        }
