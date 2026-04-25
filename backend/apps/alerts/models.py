from django.db import models
from apps.users.models import User


class Alert(models.Model):
    """User notifications for budget exceeded or anomaly detected."""
    ALERT_TYPES = [
        ('budget_exceeded', 'Budget Exceeded'),
        ('anomaly_detected', 'Anomaly Detected'),
        ('forecast_ready', 'Forecast Ready'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alerts')
    type = models.CharField(max_length=30, choices=ALERT_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    triggered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'alerts'
        ordering = ['-triggered_at']

    def __str__(self):
        return f'{self.type} | {self.user.email} | read={self.is_read}'
