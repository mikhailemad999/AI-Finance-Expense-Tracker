"""
URL configuration for AI Finance Expense Tracker
"""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('admin/', admin.site.urls),

    # OpenAPI / Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # Auth
    path('api/auth/', include('apps.users.urls')),

    # Core resources
    path('api/transactions/', include('apps.transactions.urls')),
    path('api/categories/', include('apps.categories.urls')),
    path('api/budgets/', include('apps.budgets.urls')),

    # Analytics & ML
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/ml/', include('apps.ml_management.urls')),
    path('api/alerts/', include('apps.alerts.urls')),

    # Goals
    path('api/goals/', include('apps.goals.urls')),
]
