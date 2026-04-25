from django.urls import path
from . import views

urlpatterns = [
    path('', views.AlertListView.as_view(), name='alerts-list'),
    path('<int:pk>/read/', views.AlertReadView.as_view(), name='alerts-read'),
    path('read-all/', views.AlertReadAllView.as_view(), name='alerts-read-all'),
]
