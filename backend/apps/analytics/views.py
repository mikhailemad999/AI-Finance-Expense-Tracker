import logging
from datetime import date, timedelta
from calendar import monthrange
from decimal import Decimal

from django.db.models import Sum, Count, Avg, Q
from django.db.models.functions import TruncMonth, TruncDate
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.transactions.models import Transaction
from apps.categories.models import Category
from apps.budgets.models import Budget

logger = logging.getLogger(__name__)


def api_response(data=None, message='Success', status_code=200):
    return Response({'data': data, 'message': message, 'status': status_code},
                    status=status_code)


class SummaryView(APIView):
    """GET /api/analytics/summary/?month=M&year=Y"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = date.today()
        month = int(request.query_params.get('month', today.month))
        year = int(request.query_params.get('year', today.year))

        txs = Transaction.objects.filter(
            user=request.user,
            date__month=month,
            date__year=year,
        )

        total_spent = float(
            txs.filter(amount__gt=0).aggregate(s=Sum('amount'))['s'] or 0
        )
        total_income = float(request.user.monthly_income or 0)
        savings = total_income - total_spent
        savings_rate = round((savings / total_income * 100) if total_income > 0 else 0, 1)
        anomaly_count = txs.filter(is_anomaly=True).count()

        # Category breakdown
        breakdown = list(
            txs.filter(amount__gt=0)
            .values('category__name', 'category__color')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('-total')
        )
        for b in breakdown:
            b['total'] = float(b['total'])
            b['name'] = b.pop('category__name') or 'Uncategorized'
            b['color'] = b.pop('category__color') or '#BFC9CA'

        # Daily spending last 30 days
        thirty_days_ago = today - timedelta(days=29)
        daily = list(
            Transaction.objects.filter(
                user=request.user,
                date__gte=thirty_days_ago,
                amount__gt=0,
            )
            .values('date')
            .annotate(total=Sum('amount'))
            .order_by('date')
        )
        for d in daily:
            d['total'] = float(d['total'])
            d['day'] = d.pop('date').isoformat()

        # ── Enhanced KPIs (Phase 2.4) ────────────────────────────────────────
        from apps.analytics.insights import get_enhanced_summary
        enhanced = get_enhanced_summary(request.user, month, year)

        return api_response({
            'month': month,
            'year': year,
            'total_spent': total_spent,
            'total_income': total_income,
            'savings': savings,
            'savings_rate': savings_rate,
            'anomaly_count': anomaly_count,
            'category_breakdown': breakdown,
            'daily_spending': daily,
            # Enhanced fields
            'mom_change_pct': enhanced['mom_change_pct'],
            'prev_month_spent': enhanced['prev_month_spent'],
            'burn_rate': enhanced['burn_rate'],
            'daily_average': enhanced['daily_average'],
            'budget_health': enhanced['budget_health'],
            'top_merchants': enhanced['top_merchants'],
        }, 'Summary retrieved.', 200)


class InsightsView(APIView):
    """GET /api/analytics/insights/ — AI-generated behavioral insights"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = date.today()
        month = int(request.query_params.get('month', today.month))
        year = int(request.query_params.get('year', today.year))

        from apps.analytics.insights import get_insights
        insights = get_insights(request.user, month, year)
        # Sort by priority
        insights.sort(key=lambda x: x.get('priority', 5))

        return api_response(insights, 'Insights generated.', 200)


class SubscriptionsView(APIView):
    """GET /api/analytics/subscriptions/ — detected recurring charges"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from apps.analytics.insights import get_subscriptions
        subscriptions = get_subscriptions(request.user)
        total_monthly = sum(s['amount'] for s in subscriptions if s['frequency'] == 'monthly')
        total_annual = sum(s['annual_estimate'] for s in subscriptions)

        return api_response({
            'subscriptions': subscriptions,
            'total_monthly': round(total_monthly, 2),
            'total_annual': round(total_annual, 2),
            'count': len(subscriptions),
        }, 'Subscriptions detected.', 200)


class ForecastView(APIView):
    """GET /api/analytics/forecast/ — next 3 months per category"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            import os
            from django.conf import settings
            from ml.forecaster import ExpenseForecaster

            ml_path = getattr(settings, 'ML_MODELS_PATH', 'ml/models/')
            forecast_path = os.path.join(ml_path, f'user_{request.user.id}_forecaster.h5')

            if not os.path.exists(forecast_path):
                return api_response(
                    {'forecasts': [], 'note': 'No trained forecasting model yet. Add more transactions and retrain.'},
                    'Forecast not available.', 200
                )

            forecaster = ExpenseForecaster()
            forecaster.load(forecast_path)

            # Get last 12 months totals
            monthly_data = list(
                Transaction.objects.filter(user=request.user, amount__gt=0)
                .annotate(month=TruncMonth('date'))
                .values('month')
                .annotate(total=Sum('amount'))
                .order_by('month')
            )
            if len(monthly_data) < 3:
                return api_response(
                    {'forecasts': [], 'note': 'Need at least 3 months of data for forecasting.'},
                    'Insufficient data.', 200
                )

            totals = [float(m['total']) for m in monthly_data]
            forecasts = []
            today = date.today()
            for i in range(1, 4):
                future_month = (today.month + i - 1) % 12 + 1
                future_year = today.year + ((today.month + i - 1) // 12)
                predicted = forecaster.predict_next(totals[-3:])
                totals.append(predicted)
                forecasts.append({
                    'month': future_month,
                    'year': future_year,
                    'predicted_amount': round(predicted, 2),
                })

            return api_response({'forecasts': forecasts}, 'Forecast retrieved.', 200)
        except Exception as e:
            logger.error(f'Forecast error: {e}')
            return api_response({'forecasts': [], 'error': str(e)}, 'Forecast error.', 200)


class AnomaliesView(APIView):
    """GET /api/analytics/anomalies/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        anomalies = Transaction.objects.filter(
            user=request.user, is_anomaly=True
        ).select_related('category').order_by('-date')[:50]

        # Compute user averages for explanations
        user_avg = float(
            Transaction.objects.filter(
                user=request.user, amount__gt=0
            ).aggregate(avg=Avg('amount'))['avg'] or 0
        )

        data = []
        for t in anomalies:
            # Generate human-readable anomaly reason
            reason = _explain_anomaly(t, user_avg)
            data.append({
                'id': t.id,
                'amount': float(t.amount),
                'description': t.description,
                'date': t.date.isoformat(),
                'category': t.category.name if t.category else t.ai_category,
                'anomaly_score': t.anomaly_score,
                'anomaly_reason': reason,
            })
        return api_response(data, 'Anomalies retrieved.', 200)


def _explain_anomaly(transaction, user_avg):
    """Generate a human-readable explanation for why a transaction was flagged."""
    reasons = []
    amount = float(transaction.amount)

    # Amount-based explanation
    if user_avg > 0:
        ratio = amount / user_avg
        if ratio > 3:
            reasons.append(f'Amount ${amount:.2f} is {ratio:.1f}x your average transaction of ${user_avg:.2f}')
        elif ratio > 2:
            reasons.append(f'Amount is significantly higher than your ${user_avg:.2f} average')

    # Day-based explanation
    if transaction.date.weekday() >= 5:
        reasons.append('Unusual weekend transaction')

    # Category-specific
    if transaction.category:
        cat_avg = float(
            Transaction.objects.filter(
                user=transaction.user,
                category=transaction.category,
                amount__gt=0,
            ).exclude(pk=transaction.pk).aggregate(avg=Avg('amount'))['avg'] or 0
        )
        if cat_avg > 0:
            cat_ratio = amount / cat_avg
            if cat_ratio > 2:
                reasons.append(
                    f'This is {cat_ratio:.1f}x your average {transaction.category.name} '
                    f'expense of ${cat_avg:.2f}'
                )

    if not reasons:
        reasons.append('Unusual spending pattern detected by AI model')

    return '. '.join(reasons) + '.'


class TrendsView(APIView):
    """GET /api/analytics/trends/ — 6-month category trend"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        today = date.today()
        six_months_ago = date(
            today.year - (1 if today.month <= 6 else 0),
            (today.month - 6) % 12 or 12,
            1,
        )

        data = list(
            Transaction.objects.filter(
                user=request.user,
                date__gte=six_months_ago,
                amount__gt=0,
            )
            .annotate(month=TruncMonth('date'))
            .values('month', 'category__name', 'category__color')
            .annotate(total=Sum('amount'))
            .order_by('month', 'category__name')
        )

        # Restructure: {month: [{category, total, color}]}
        trends = {}
        for row in data:
            key = row['month'].strftime('%Y-%m')
            trends.setdefault(key, []).append({
                'category': row['category__name'] or 'Uncategorized',
                'color': row['category__color'] or '#BFC9CA',
                'total': float(row['total']),
            })

        # Also compute monthly totals
        monthly_totals = list(
            Transaction.objects.filter(
                user=request.user,
                date__gte=six_months_ago,
                amount__gt=0,
            )
            .annotate(month=TruncMonth('date'))
            .values('month')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )
        monthly = [
            {'month': m['month'].strftime('%Y-%m'), 'total': float(m['total'])}
            for m in monthly_totals
        ]

        return api_response({
            'category_trends': trends,
            'monthly_totals': monthly,
        }, 'Trends retrieved.', 200)
