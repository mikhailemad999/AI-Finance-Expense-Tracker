import os
import django
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.users.models import User
from apps.analytics.views import SummaryView, InsightsView
from rest_framework.test import APIRequestFactory, force_authenticate

def debug():
    user = User.objects.first()
    if not user:
        print("No user found")
        return

    print(f"Final Debug for user: {user.email}")
    
    factory = APIRequestFactory()
    
    print("\nSummaryView:")
    request = factory.get('/api/analytics/summary/')
    force_authenticate(request, user=user)
    view = SummaryView.as_view()
    response = view(request)
    print("Status:", response.status_code)
    if response.status_code == 200:
        print("Data Keys:", response.data['data'].keys())
        print("Daily Spending sample:", response.data['data']['daily_spending'][:2])

    print("\nInsightsView:")
    request = factory.get('/api/analytics/insights/')
    force_authenticate(request, user=user)
    view = InsightsView.as_view()
    response = view(request)
    print("Status:", response.status_code)
    if response.status_code == 200:
        print("Insights Count:", len(response.data['data']))

if __name__ == "__main__":
    debug()
