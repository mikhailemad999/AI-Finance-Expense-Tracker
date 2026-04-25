from django.db.models import Sum
from rest_framework import serializers
from apps.transactions.models import Transaction
from .models import Budget


class BudgetSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_color = serializers.CharField(source='category.color', read_only=True)
    spent = serializers.SerializerMethodField()
    remaining = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = Budget
        fields = [
            'id', 'category', 'category_name', 'category_color',
            'monthly_limit', 'month', 'year',
            'spent', 'remaining', 'percentage', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def get_spent(self, obj):
        result = Transaction.objects.filter(
            user=obj.user,
            category=obj.category,
            date__month=obj.month,
            date__year=obj.year,
            amount__gt=0,
        ).aggregate(total=Sum('amount'))
        return float(result['total'] or 0)

    def get_remaining(self, obj):
        return float(obj.monthly_limit) - self.get_spent(obj)

    def get_percentage(self, obj):
        spent = self.get_spent(obj)
        if float(obj.monthly_limit) == 0:
            return 0
        return round((spent / float(obj.monthly_limit)) * 100, 1)

    def validate(self, attrs):
        user = self.context['request'].user
        attrs['user'] = user
        if attrs.get('monthly_limit', 0) <= 0:
            raise serializers.ValidationError('Monthly limit must be positive.')
        if not 1 <= attrs.get('month', 1) <= 12:
            raise serializers.ValidationError('Month must be between 1 and 12.')
        return attrs

    def create(self, validated_data):
        # Upsert: update if exists, create otherwise
        obj, created = Budget.objects.update_or_create(
            user=validated_data['user'],
            category=validated_data['category'],
            month=validated_data['month'],
            year=validated_data['year'],
            defaults={'monthly_limit': validated_data['monthly_limit']},
        )
        return obj
