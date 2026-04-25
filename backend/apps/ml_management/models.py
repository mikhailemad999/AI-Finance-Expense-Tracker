from django.db import models
from apps.users.models import User
from apps.categories.models import Category


class MLModel(models.Model):
    """Tracks per-user trained ML model metadata."""
    MODEL_TYPES = [
        ('classifier', 'Classifier'),
        ('anomaly', 'Anomaly Detector'),
        ('forecaster', 'Forecaster'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('training', 'Training'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ml_models')
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    accuracy = models.FloatField(null=True, blank=True)
    file_path = models.CharField(max_length=255, blank=True)
    trained_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ml_models'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.email} | {self.model_type} | {self.status}'


class Forecast(models.Model):
    """Stored monthly forecasts per category."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='forecasts')
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, null=True, blank=True
    )
    predicted_amount = models.DecimalField(max_digits=12, decimal_places=2)
    month = models.IntegerField()
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'forecasts'
        ordering = ['year', 'month']
