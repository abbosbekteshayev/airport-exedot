from django.urls import path, include
from rest_framework.routers import DefaultRouter
from apps.user.views import CheckPointUserViewSet


router = DefaultRouter()
router.register(r'', CheckPointUserViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]