from django.db.models.signals import post_save
from django.dispatch import receiver
import os
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender='transactions.Transaction')
def run_ai_pipeline(sender, instance, created, **kwargs):
    """Automatically classify and detect anomalies on new transactions."""
    if not created:
        return

    from django.conf import settings
    user_id = instance.user_id
    ml_path = getattr(settings, 'ML_MODELS_PATH', 'ml/models/')

    updates = {}

    # ── Classifier ──────────────────────────────────────────────────────────
    classifier_path = os.path.join(ml_path, f'user_{user_id}_classifier.pkl')
    if not os.path.exists(classifier_path):
        classifier_path = os.path.join(ml_path, 'baseline_classifier.pkl')
    
    if os.path.exists(classifier_path):
        try:
            from ml.classifier import TransactionClassifier
            clf = TransactionClassifier()
            clf.load(classifier_path)
            label, confidence = clf.predict(instance.description)
            updates['ai_category'] = label
            updates['confidence_score'] = confidence
            logger.info(f'[AI] Classified tx {instance.id} using {os.path.basename(classifier_path)}: {label} ({confidence})')
        except Exception as e:
            logger.error(f'[AI] Classifier error for tx {instance.id}: {e}')

    # ── Anomaly Detector ─────────────────────────────────────────────────────
    anomaly_path = os.path.join(ml_path, f'user_{user_id}_anomaly.pkl')
    if not os.path.exists(anomaly_path):
        anomaly_path = os.path.join(ml_path, 'baseline_anomaly.pkl')

    if os.path.exists(anomaly_path):
        try:
            from ml.anomaly_detector import AnomalyDetector
            detector = AnomalyDetector()
            detector.load(anomaly_path)
            is_anomaly, score = detector.predict(instance)
            updates['is_anomaly'] = is_anomaly
            updates['anomaly_score'] = score
            if is_anomaly:
                _create_anomaly_alert(instance)
            logger.info(f'[AI] Anomaly check tx {instance.id} using {os.path.basename(anomaly_path)}: {is_anomaly}')
        except Exception as e:
            logger.error(f'[AI] Anomaly error for tx {instance.id}: {e}')

    if updates:
        sender.objects.filter(pk=instance.pk).update(**updates)

    # ── Budget Alert Check ───────────────────────────────────────────────────
    _check_budget_alert(instance)


def _create_anomaly_alert(transaction):
    try:
        from apps.alerts.models import Alert
        Alert.objects.create(
            user=transaction.user,
            type='anomaly_detected',
            message=(
                f'Unusual transaction detected: {transaction.description} '
                f'(${transaction.amount}) on {transaction.date}'
            ),
        )
    except Exception as e:
        logger.error(f'[AI] Alert creation error: {e}')


def _check_budget_alert(transaction):
    try:
        from apps.budgets.models import Budget
        from apps.alerts.models import Alert
        from django.db.models import Sum

        if not transaction.category:
            return

        budgets = Budget.objects.filter(
            user=transaction.user,
            category=transaction.category,
            month=transaction.date.month,
            year=transaction.date.year,
        )
        for budget in budgets:
            spent = transaction.__class__.objects.filter(
                user=transaction.user,
                category=transaction.category,
                date__month=transaction.date.month,
                date__year=transaction.date.year,
            ).aggregate(total=Sum('amount'))['total'] or 0

            if spent > budget.monthly_limit:
                Alert.objects.get_or_create(
                    user=transaction.user,
                    type='budget_exceeded',
                    message=(
                        f'Budget exceeded for {transaction.category.name}: '
                        f'Spent ${spent:.2f} of ${budget.monthly_limit:.2f} limit.'
                    ),
                )
    except Exception as e:
        logger.error(f'[AI] Budget alert error: {e}')
