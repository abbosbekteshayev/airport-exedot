from django.urls import path, include

urlpatterns = [
    path('auth/', include('apps.user.urls.auth')),
    path('applications/', include('apps.user.urls.application')),
    path('programs/', include('apps.user.urls.program')),
    path('roles/', include('apps.user.urls.role')),
    path('checkpoints/', include('apps.checkpoints.urls.checkpoints')),
    path('checkpoint-users/', include('apps.user.urls.checkpoint_user')),
    path('users/', include('apps.user.urls.user')),
    path('password/', include('apps.user.urls.password')),


    path('crossings/', include('apps.crossings.urls.crossings')),
    path('visa/', include('apps.crossings.urls.visa')),
    path('transport/', include('apps.crossings.urls.transport')),

    path('train-schedules/', include('apps.crossings.urls.train_schedule')),
    path('flight-plans/', include('apps.crossings.urls.flight_plan')),
    path('vehicle-schedules/', include('apps.crossings.urls.vehicle_schedule')),

    # Chat API
    path('chats/', include('apps.chat.urls.chat')),

    # Files API
    path('files/', include('apps.files.urls')),
]
