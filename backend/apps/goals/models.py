from django.db import models
from apps.users.models import User


class SavingsGoal(models.Model):
    """Personal savings goal with progress tracking."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='savings_goals')
    name = models.CharField(max_length=150)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    current_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deadline = models.DateField(null=True, blank=True)
    emoji = models.CharField(max_length=10, default='🎯')
    color = models.CharField(max_length=7, default='#6366f1')
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'savings_goals'
        ordering = ['-created_at']

    @property
    def progress(self):
        if self.target_amount > 0:
            return round(float(self.current_amount) / float(self.target_amount) * 100, 1)
        return 0

    @property
    def remaining(self):
        return max(0, float(self.target_amount) - float(self.current_amount))

    def __str__(self):
        return f'{self.user.email} | {self.name} ({self.progress}%)'
