from django.urls import path
from apps.crossings.views import (
    FlightPlanListAPIView,
    FlightPlanDirectionsListAPIView,
    FlightPlanDepartureCitiesListAPIView,
    FlightPlanDestinationCitiesListAPIView,
    FlightPlanTransitCitiesListAPIView
)


urlpatterns = [
    path('', FlightPlanListAPIView.as_view(), name='flight-plan-list'),
    path(
        'directions/',
        FlightPlanDirectionsListAPIView.as_view(),
        name='flight-plan-directions-list'
    ),
    path(
        'departure-cities/',
        FlightPlanDepartureCitiesListAPIView.as_view(),
        name='flight-plan-departure-cities-list'
    ),
    path(
        'destination-cities/',
        FlightPlanDestinationCitiesListAPIView.as_view(),
        name='flight-plan-destination-cities-list'
    ),
    path(
        'transit-cities/',
        FlightPlanTransitCitiesListAPIView.as_view(),
        name='flight-plan-transit-cities-list'
    ),
]