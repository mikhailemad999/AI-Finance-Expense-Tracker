from django.urls import path
from . import views

urlpatterns = [
    path('train/', views.TrainView.as_view(), name='ml-train'),
    path('status/', views.StatusView.as_view(), name='ml-status'),
]
