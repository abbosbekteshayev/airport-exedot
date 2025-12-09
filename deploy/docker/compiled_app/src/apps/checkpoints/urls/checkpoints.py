from django.urls import path, include
from rest_framework import routers

from ..views.checkpoints import (
    DestinationCountryListAPIView,
    CheckPointTypeListAPIView,
    BorderRegionListAPIView,
    BorderCheckPointViewSet
)

router = routers.DefaultRouter()
router.register('', BorderCheckPointViewSet, basename='border-checkpoint')

urlpatterns = [
    path('destination-countries/', DestinationCountryListAPIView.as_view(), name='country-list'),
    path('types/', CheckPointTypeListAPIView.as_view(), name='checkpoint-type-list'),
    path('border-regions/', BorderRegionListAPIView.as_view(), name='border-region-list'),
    path('', include(router.urls), name='border-checkpoint')
]
