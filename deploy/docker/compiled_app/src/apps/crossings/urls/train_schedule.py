from django.urls import path

from apps.crossings.views.train_schedule import TrainScheduleListAPIView

urlpatterns = [
    path('', TrainScheduleListAPIView.as_view(), name='train-schedule-list'),
]
