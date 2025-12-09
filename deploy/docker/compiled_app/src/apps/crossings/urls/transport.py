from ..views.transport import (
    TransportCategoryViewSet
)

from django.urls import path, include
from rest_framework.routers import DefaultRouter



router = DefaultRouter()
router.register(r'', TransportCategoryViewSet, basename='transport-category')


urlpatterns = [
    path('categories/', include(router.urls)),
]