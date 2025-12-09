from django.urls import path

from apps.crossings.views.vehicle_schedule import VehicleScheduleListAPIView

urlpatterns = [
    path('', VehicleScheduleListAPIView.as_view(), name='vehicle-schedule-list'),
]
