from django.db import models
from apps.users.models import User
from apps.categories.models import Category


class Transaction(models.Model):
    """Core financial transaction record."""
    SOURCE_CHOICES = [
        ('manual', 'Manual'),
        ('csv', 'CSV Import'),
        ('api', 'Bank API'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='transactions'
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()
    date = models.DateField()
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='transactions'
    )
    # AI enrichment fields
    ai_category = models.CharField(max_length=100, blank=True, default='')
    confidence_score = models.FloatField(default=0.0)
    is_anomaly = models.BooleanField(default=False)
    anomaly_score = models.FloatField(default=0.0)
    # Metadata
    source = models.CharField(
        max_length=20, choices=SOURCE_CHOICES, default='manual'
    )
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f'{self.user.email} | {self.amount} | {self.description[:30]}'
