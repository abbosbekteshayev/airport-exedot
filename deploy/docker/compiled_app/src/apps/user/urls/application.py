from django.urls import path

from ..views.role import (
    ApplicationListAPIView
)

urlpatterns = [
    path('', ApplicationListAPIView.as_view(), name='application-list')
]
