from django.contrib import admin
from .models import User

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'username', 'currency', 'monthly_income', 'date_joined']
    search_fields = ['email', 'username']
    list_filter = ['currency', 'is_active']
