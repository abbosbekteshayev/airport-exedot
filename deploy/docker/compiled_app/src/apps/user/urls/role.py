from django.urls import path, include
from rest_framework import routers

from ..views.role import (
    RoleViewSet
)
router = routers.DefaultRouter()
router.register(r'', RoleViewSet, basename='role')

urlpatterns = [
    path('', include(router.urls), name='role-list'),
]
