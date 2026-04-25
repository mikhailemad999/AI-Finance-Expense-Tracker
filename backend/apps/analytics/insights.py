"""
Smart Insights Engine
Generates personalized, actionable financial insights from user data.
"""
import logging
from datetime import date, timedelta
from decimal import Decimal
from django.db.models import Sum, Count, Avg, Q, F
from django.db.models.functions import TruncMonth, TruncDate, ExtractWeekDay

from apps.transactions.models import Transaction
from apps.budgets.models import Budget

logger = logging.getLogger(__name__)


def get_insights(user, month=None, year=None):
    """Generate 5-7 smart text insights for the user."""
    today = date.today()
    month = month or today.month
    year = year or today.year

    insights = []

    try:
        insights += _mom_category_changes(user, month, year)
    except Exception as e:
        logger.warning(f'Insight MoM error: {e}')

    try:
        insights += _weekday_vs_weekend(user, month, year)
    except Exception as e:
        logger.warning(f'Insight weekday error: {e}')

    try:
        insights += _subscription_hints(user)
    except Exception as e:
        logger.warning(f'Insight subscription error: {e}')

    try:
        insights += _budget_warnings(user, month, year)
    except Exception as e:
        logger.warning(f'Insight budget error: {e}')

    try:
        insights += _spending_pace(user, month, year)
    except Exception as e:
        logger.warning(f'Insight pace error: {e}')

    # Limit to top 7 and sort by priority
    return insights[:7]


def _mom_category_changes(user, month, year):
    """Compare category spending vs last month."""
    insights = []

    # Previous month
    if month == 1:
        prev_month, prev_year = 12, year - 1
    else:
        prev_month, prev_year = month - 1, year

    current = dict(
        Transaction.objects.filter(
            user=user, date__month=month, date__year=year, amount__gt=0
        ).values('category__name')
        .annotate(total=Sum('amount'))
        .values_list('category__name', 'total')
    )

    previous = dict(
        Transaction.objects.filter(
            user=user, date__month=prev_month, date__year=prev_year, amount__gt=0
        ).values('category__name')
        .annotate(total=Sum('amount'))
        .values_list('category__name', 'total')
    )

    for cat, curr_total in current.items():
        if not cat:
            continue
        prev_total = previous.get(cat, Decimal('0'))
        if prev_total > 0:
            change = float((curr_total - prev_total) / prev_total * 100)
            if change > 20:
                insights.append({
                    'type': 'warning',
                    'icon': '📈',
                    'text': f'Your {cat} spending is up {change:.0f}% compared to last month.',
                    'priority': 1,
                })
            elif change < -20:
                insights.append({
                    'type': 'success',
                    'icon': '📉',
                    'text': f'Great job! Your {cat} spending dropped {abs(change):.0f}% from last month.',
                    'priority': 3,
                })

    return insights


def _weekday_vs_weekend(user, month, year):
    """Compare weekday vs weekend average spending."""
    insights = []

    txs = Transaction.objects.filter(
        user=user, date__month=month, date__year=year, amount__gt=0
    )

    # Django ExtractWeekDay: 1=Sunday ... 7=Saturday
    weekday_avg = txs.filter(
        date__week_day__in=[2, 3, 4, 5, 6]  # Mon-Fri
    ).aggregate(avg=Avg('amount'))['avg']

    weekend_avg = txs.filter(
        date__week_day__in=[1, 7]  # Sun, Sat
    ).aggregate(avg=Avg('amount'))['avg']

    if weekday_avg and weekend_avg:
        if float(weekend_avg) > float(weekday_avg) * 1.3:
            ratio = float(weekend_avg) / float(weekday_avg)
            insights.append({
                'type': 'info',
                'icon': '🗓️',
                'text': f'You spend {ratio:.1f}x more on weekends (${float(weekend_avg):.0f} avg) than weekdays (${float(weekday_avg):.0f} avg).',
                'priority': 2,
            })

    return insights


def _subscription_hints(user):
    """Detect likely recurring subscriptions."""
    insights = []

    # Look for merchants appearing 2+ times in last 90 days with similar amounts
    ninety_days_ago = date.today() - timedelta(days=90)
    recurring = (
        Transaction.objects.filter(
            user=user, date__gte=ninety_days_ago, amount__gt=0
        )
        .values('description')
        .annotate(
            count=Count('id'),
            avg_amount=Avg('amount'),
            total=Sum('amount'),
        )
        .filter(count__gte=2)
        .order_by('-count')[:5]
    )

    sub_count = sum(1 for r in recurring if r['count'] >= 2)
    if sub_count > 0:
        total_monthly = sum(
            float(r['avg_amount']) for r in recurring if r['count'] >= 2
        )
        insights.append({
            'type': 'info',
            'icon': '🔄',
            'text': f'You have ~{sub_count} recurring charges totaling ~${total_monthly:.0f}/month.',
            'priority': 2,
        })

    return insights


def _budget_warnings(user, month, year):
    """Check which budgets are nearing limits."""
    insights = []

    budgets = Budget.objects.filter(
        user=user, month=month, year=year
    ).select_related('category')

    for budget in budgets:
        spent = Transaction.objects.filter(
            user=user,
            category=budget.category,
            date__month=month,
            date__year=year,
            amount__gt=0,
        ).aggregate(s=Sum('amount'))['s'] or Decimal('0')

        pct = float(spent) / float(budget.monthly_limit) * 100 if budget.monthly_limit else 0

        if pct >= 100:
            insights.append({
                'type': 'danger',
                'icon': '🚨',
                'text': f'{budget.category.name} budget exceeded: ${float(spent):.0f} of ${float(budget.monthly_limit):.0f} ({pct:.0f}%).',
                'priority': 0,
            })
        elif pct >= 80:
            insights.append({
                'type': 'warning',
                'icon': '⚠️',
                'text': f'{budget.category.name} budget is at {pct:.0f}%. Only ${float(budget.monthly_limit) - float(spent):.0f} remaining.',
                'priority': 1,
            })

    return insights


def _spending_pace(user, month, year):
    """Analyze spending pace — will user exceed income?"""
    insights = []
    today = date.today()

    if today.month != month or today.year != year:
        return insights

    days_elapsed = today.day
    if days_elapsed < 3:
        return insights

    import calendar
    days_in_month = calendar.monthrange(year, month)[1]

    total_spent = float(
        Transaction.objects.filter(
            user=user, date__month=month, date__year=year, amount__gt=0
        ).aggregate(s=Sum('amount'))['s'] or 0
    )

    daily_avg = total_spent / days_elapsed
    projected = daily_avg * days_in_month

    income = float(user.monthly_income or 0)

    if income > 0 and projected > income * 1.1:
        insights.append({
            'type': 'danger',
            'icon': '🔥',
            'text': f'At your current pace (${daily_avg:.0f}/day), you\'ll spend ~${projected:.0f} this month — {((projected / income) * 100):.0f}% of your income.',
            'priority': 0,
        })
    elif income > 0 and projected < income * 0.7:
        savings_pct = ((income - projected) / income) * 100
        insights.append({
            'type': 'success',
            'icon': '💰',
            'text': f'You\'re on track to save ~{savings_pct:.0f}% of your income this month. Keep it up!',
            'priority': 4,
        })

    return insights


def get_enhanced_summary(user, month, year):
    """Compute enhanced dashboard KPIs: MoM change, burn rate, budget health, top merchants."""
    today = date.today()

    # Previous month
    if month == 1:
        prev_month, prev_year = 12, year - 1
    else:
        prev_month, prev_year = month - 1, year

    # Current month spend
    current_spent = float(
        Transaction.objects.filter(
            user=user, date__month=month, date__year=year, amount__gt=0
        ).aggregate(s=Sum('amount'))['s'] or 0
    )

    # Previous month spend
    prev_spent = float(
        Transaction.objects.filter(
            user=user, date__month=prev_month, date__year=prev_year, amount__gt=0
        ).aggregate(s=Sum('amount'))['s'] or 0
    )

    # MoM change
    if prev_spent > 0:
        mom_change_pct = round((current_spent - prev_spent) / prev_spent * 100, 1)
    else:
        mom_change_pct = 0

    # Burn rate (projected monthly spend)
    import calendar
    days_in_month = calendar.monthrange(year, month)[1]
    days_elapsed = today.day if today.month == month and today.year == year else days_in_month
    daily_avg = current_spent / max(1, days_elapsed)
    burn_rate = round(daily_avg * days_in_month, 2)

    # Budget health score (0-100)
    budgets = Budget.objects.filter(user=user, month=month, year=year)
    if budgets.exists():
        scores = []
        for b in budgets:
            spent = float(
                Transaction.objects.filter(
                    user=user, category=b.category,
                    date__month=month, date__year=year, amount__gt=0
                ).aggregate(s=Sum('amount'))['s'] or 0
            )
            limit = float(b.monthly_limit)
            if limit > 0:
                usage = spent / limit
                # Score: 100 = under 50%, 75 = at 80%, 50 = at 100%, 0 = 2x over
                score = max(0, min(100, round(100 - (usage * 50))))
                scores.append(score)
        budget_health = round(sum(scores) / len(scores)) if scores else 100
    else:
        budget_health = None  # No budgets set

    # Top merchants
    top_merchants = list(
        Transaction.objects.filter(
            user=user, date__month=month, date__year=year, amount__gt=0
        )
        .values('description')
        .annotate(total=Sum('amount'), count=Count('id'))
        .order_by('-total')[:5]
    )
    for m in top_merchants:
        m['total'] = float(m['total'])

    return {
        'mom_change_pct': mom_change_pct,
        'prev_month_spent': prev_spent,
        'burn_rate': burn_rate,
        'daily_average': round(daily_avg, 2),
        'budget_health': budget_health,
        'top_merchants': top_merchants,
    }


def get_subscriptions(user):
    """Detect recurring subscription-like transactions."""
    ninety_days_ago = date.today() - timedelta(days=90)

    # Group by description, find repeaters with consistent amounts
    candidates = list(
        Transaction.objects.filter(
            user=user, date__gte=ninety_days_ago, amount__gt=0
        )
        .values('description')
        .annotate(
            count=Count('id'),
            avg_amount=Avg('amount'),
            total_spent=Sum('amount'),
            last_date=F('date'),
        )
        .filter(count__gte=2)
        .order_by('-count')
    )

    subscriptions = []
    for c in candidates:
        avg = float(c['avg_amount'])
        # Estimate frequency
        count = c['count']
        freq = 'monthly' if count <= 4 else 'weekly' if count > 8 else 'bi-weekly'
        annual_est = avg * 12 if freq == 'monthly' else avg * 26 if freq == 'bi-weekly' else avg * 52

        subscriptions.append({
            'name': c['description'],
            'amount': round(avg, 2),
            'frequency': freq,
            'occurrences': count,
            'total_spent': float(c['total_spent']),
            'annual_estimate': round(annual_est, 2),
        })

    return subscriptions[:15]
