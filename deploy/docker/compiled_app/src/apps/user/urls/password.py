from django.urls import path
from apps.user.views import ForceChangePasswordAPIView

urlpatterns = [
    path('force-change/', ForceChangePasswordAPIView.as_view(), name='force-password-change'),
]

