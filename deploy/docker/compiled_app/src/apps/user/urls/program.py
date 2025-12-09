from django.urls import path

from ..views.role import (
    ProgramListAPIView
)

urlpatterns = [
    path('', ProgramListAPIView.as_view(), name='program-list')
]
