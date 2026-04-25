from django.db import models
from apps.users.models import User


class Category(models.Model):
    """Expense/income category, per-user with defaults."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#378ADD')
    icon = models.CharField(max_length=50, blank=True, default='tag')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'categories'
        unique_together = ['user', 'name']
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.user.email})'


# Default categories seeded per user
DEFAULT_CATEGORIES = [
    {'name': 'Food & Dining',    'color': '#FF6B6B', 'icon': 'utensils'},
    {'name': 'Transportation',   'color': '#4ECDC4', 'icon': 'car'},
    {'name': 'Shopping',         'color': '#45B7D1', 'icon': 'shopping-bag'},
    {'name': 'Entertainment',    'color': '#96CEB4', 'icon': 'film'},
    {'name': 'Healthcare',       'color': '#FFEAA7', 'icon': 'heart'},
    {'name': 'Housing',          'color': '#DDA0DD', 'icon': 'home'},
    {'name': 'Utilities',        'color': '#98D8C8', 'icon': 'zap'},
    {'name': 'Education',        'color': '#F7DC6F', 'icon': 'book'},
    {'name': 'Travel',           'color': '#85C1E9', 'icon': 'plane'},
    {'name': 'Salary',           'color': '#82E0AA', 'icon': 'briefcase'},
    {'name': 'Investment',       'color': '#FAD7A0', 'icon': 'trending-up'},
    {'name': 'Other',            'color': '#BFC9CA', 'icon': 'more-horizontal'},
]
