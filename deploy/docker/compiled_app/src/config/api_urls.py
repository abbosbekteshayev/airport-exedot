from django.urls import path, include
from django.http import JsonResponse
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


def api_root(request):
    """Корневой endpoint API с информацией о доступных endpoints"""
    return JsonResponse({
        "message": "Airport API",
        "version": "1.0.0",
        "endpoints": {
            "v1": "/api/v1/",
            "swagger_docs": "/api/docs/",
            "redoc_docs": "/api/redoc/",
            "schema": "/api/schema/",
        },
        "documentation": "Visit /api/docs/ for interactive API documentation"
    })


urlpatterns = [
    path('', api_root, name='api-root'),
    path('v1/', include('config.api_v1_urls')),

    path("schema/", SpectacularAPIView.as_view(), name="schema"),

    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),

    path("redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
