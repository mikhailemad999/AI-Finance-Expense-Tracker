from rest_framework import serializers
from .models import Category


class CategorySerializer(serializers.ModelSerializer):
    transaction_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'color', 'icon', 'is_default',
                  'transaction_count', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_transaction_count(self, obj):
        return obj.transactions.count()

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)
