import os
import logging
from datetime import datetime

from celery import shared_task
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task(bind=True, name='ml.train_user_models')
def train_user_models(self, user_id):
    """Async Celery task to retrain all ML models for a given user."""
    from apps.users.models import User
    from apps.transactions.models import Transaction
    from apps.ml_management.models import MLModel

    ml_path = getattr(settings, 'ML_MODELS_PATH', 'ml/models/')
    os.makedirs(ml_path, exist_ok=True)

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        logger.error(f'[ML] User {user_id} not found.')
        return {'error': 'User not found'}

    transactions = Transaction.objects.filter(user=user)
    results = {}

    # ── Train Classifier ────────────────────────────────────────────────────
    categorized = transactions.exclude(
        category__isnull=True
    ).select_related('category')

    if categorized.count() >= 10:
        try:
            from ml.classifier import TransactionClassifier

            ml_record, _ = MLModel.objects.update_or_create(
                user=user, model_type='classifier',
                defaults={'status': 'training'}
            )

            descriptions = [t.description for t in categorized]
            labels = [t.category.name for t in categorized]

            clf = TransactionClassifier()
            clf.train(descriptions, labels)

            path = os.path.join(ml_path, f'user_{user_id}_classifier.pkl')
            clf.save(path)

            # Quick accuracy check
            correct = sum(
                1 for d, l in zip(descriptions, labels)
                if clf.predict(d)[0] == l
            )
            accuracy = round(correct / len(labels), 4)

            ml_record.status = 'completed'
            ml_record.accuracy = accuracy
            ml_record.file_path = path
            ml_record.trained_at = datetime.utcnow()
            ml_record.save()
            results['classifier'] = {'status': 'completed', 'accuracy': accuracy}
            logger.info(f'[ML] Classifier trained for user {user_id}: {accuracy}')
        except Exception as e:
            logger.error(f'[ML] Classifier training failed: {e}')
            MLModel.objects.filter(user=user, model_type='classifier').update(
                status='failed', error_message=str(e)
            )
            results['classifier'] = {'status': 'failed', 'error': str(e)}
    else:
        results['classifier'] = {'status': 'skipped', 'reason': 'Need at least 10 categorized transactions.'}

    # ── Train Anomaly Detector ────────────────────────────────────────────
    if transactions.count() >= 20:
        try:
            from ml.anomaly_detector import AnomalyDetector

            ml_record, _ = MLModel.objects.update_or_create(
                user=user, model_type='anomaly',
                defaults={'status': 'training'}
            )

            detector = AnomalyDetector()
            tx_list = list(transactions.all())
            detector.train(tx_list)

            path = os.path.join(ml_path, f'user_{user_id}_anomaly.pkl')
            detector.save(path)

            ml_record.status = 'completed'
            ml_record.file_path = path
            ml_record.trained_at = datetime.utcnow()
            ml_record.save()
            results['anomaly'] = {'status': 'completed'}
            logger.info(f'[ML] Anomaly detector trained for user {user_id}')
        except Exception as e:
            logger.error(f'[ML] Anomaly training failed: {e}')
            MLModel.objects.filter(user=user, model_type='anomaly').update(
                status='failed', error_message=str(e)
            )
            results['anomaly'] = {'status': 'failed', 'error': str(e)}
    else:
        results['anomaly'] = {'status': 'skipped', 'reason': 'Need at least 20 transactions.'}

    # ── Train Forecaster ─────────────────────────────────────────────────
    from django.db.models import Sum
    from django.db.models.functions import TruncMonth

    monthly = list(
        transactions.filter(amount__gt=0)
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    if len(monthly) >= 6:
        try:
            from ml.forecaster import ExpenseForecaster

            ml_record, _ = MLModel.objects.update_or_create(
                user=user, model_type='forecaster',
                defaults={'status': 'training'}
            )

            totals = [float(m['total']) for m in monthly]
            forecaster = ExpenseForecaster()
            forecaster.train(totals)

            path = os.path.join(ml_path, f'user_{user_id}_forecaster.h5')
            forecaster.save(path)

            ml_record.status = 'completed'
            ml_record.file_path = path
            ml_record.trained_at = datetime.utcnow()
            ml_record.save()
            results['forecaster'] = {'status': 'completed'}
            logger.info(f'[ML] Forecaster trained for user {user_id}')
        except Exception as e:
            logger.error(f'[ML] Forecaster training failed: {e}')
            MLModel.objects.filter(user=user, model_type='forecaster').update(
                status='failed', error_message=str(e)
            )
            results['forecaster'] = {'status': 'failed', 'error': str(e)}
    else:
        results['forecaster'] = {'status': 'skipped', 'reason': 'Need at least 6 months of data.'}

    return results
