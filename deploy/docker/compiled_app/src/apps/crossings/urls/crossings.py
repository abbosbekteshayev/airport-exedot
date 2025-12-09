from django.urls import path

from apps.crossings.views import CrossingPhotoVerificationView
from apps.crossings.views import (
    BorderCrossingFormCreateAPIView,
    DocumentTypeListAPIView,
    CitizenshipListAPIView,
    GendersListAPIView,
    ViolationTypesListAPIView,
    AccompanyingPersonListView,
)
from apps.crossings.views import (
    PersonCrossingHistoryListAPIView,
)
from apps.crossings.views.crossing_photos import PhotoComparisonAPIView

urlpatterns = [
    path('', BorderCrossingFormCreateAPIView.as_view(), name='create-crossing'), # POST: api/v1/crossings/
    path('document-types/', DocumentTypeListAPIView.as_view(), name='document-types'),
    path('citizenships/', CitizenshipListAPIView.as_view(), name='citizenships'),
    path('genders/', GendersListAPIView.as_view(), name='genders'),
    path('violation-types/', ViolationTypesListAPIView.as_view(), name='violation_types'),
    path('accompanying-persons/', AccompanyingPersonListView.as_view(), name='accompanying-persons'),

    path('photos/verify/', CrossingPhotoVerificationView.as_view(), name = 'crossing-photos-verify'),
    path('photos/compare/', PhotoComparisonAPIView.as_view(), name = 'crossing-photos-compare'),

    path('history/', PersonCrossingHistoryListAPIView.as_view(), name='person-crossing-history'),
]


