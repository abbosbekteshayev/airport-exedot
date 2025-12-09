from django.urls import path, include
from rest_framework.routers import DefaultRouter

from ..views.visa import (
    VisaTypeListAPIView,
    TravelPurposeListAPIView,
    VisaEntryTypesAPIView,
    StayDurationListAPIView
)

router = DefaultRouter()

urlpatterns = [
    path('types/', VisaTypeListAPIView.as_view(), name='visa-types'),
    path('travel-purposes/', TravelPurposeListAPIView.as_view(), name='travel-purposes'),
    path('entry-types/', VisaEntryTypesAPIView.as_view(), name='visa-entry-types'),
    path('stay-durations/', StayDurationListAPIView.as_view(), name='stay-durations'),  # new
]