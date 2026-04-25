from django.urls import path
from . import views

urlpatterns = [
    path('summary/', views.SummaryView.as_view(), name='analytics-summary'),
    path('forecast/', views.ForecastView.as_view(), name='analytics-forecast'),
    path('anomalies/', views.AnomaliesView.as_view(), name='analytics-anomalies'),
    path('trends/', views.TrendsView.as_view(), name='analytics-trends'),
    path('insights/', views.InsightsView.as_view(), name='analytics-insights'),
    path('subscriptions/', views.SubscriptionsView.as_view(), name='analytics-subscriptions'),
]
