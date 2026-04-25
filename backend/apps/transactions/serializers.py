import csv
import io
from datetime import date
from django.utils import timezone
from rest_framework import serializers
from apps.categories.models import Category
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    category_color = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            'id', 'amount', 'description', 'date', 'category', 'category_name',
            'category_color', 'ai_category', 'confidence_score', 'is_anomaly',
            'anomaly_score', 'source', 'notes', 'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'ai_category', 'confidence_score', 'is_anomaly',
            'anomaly_score', 'created_at', 'updated_at',
        ]

    def get_category_name(self, obj):
        return obj.category.name if obj.category else obj.ai_category or 'Uncategorized'

    def get_category_color(self, obj):
        return obj.category.color if obj.category else '#BFC9CA'

    def validate_amount(self, value):
        if value == 0:
            raise serializers.ValidationError('Amount cannot be zero.')
        return value

    def validate_date(self, value):
        if value > date.today():
            raise serializers.ValidationError('Date cannot be in the future.')
        return value

    def validate_category(self, value):
        if value and value.user != self.context['request'].user:
            raise serializers.ValidationError('Category does not belong to you.')
        return value

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)


class CSVImportSerializer(serializers.Serializer):
    file = serializers.FileField()
    default_category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), required=False
    )

    def validate_file(self, value):
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError('Only CSV files are supported.')
        if value.size > 5 * 1024 * 1024:  # 5 MB limit
            raise serializers.ValidationError('File size exceeds 5 MB.')
        return value

    def parse_csv(self, file, user):
        """Parse CSV and return list of transaction dicts."""
        decoded = file.read().decode('utf-8-sig')
        reader = csv.DictReader(io.StringIO(decoded))
        transactions = []
        errors = []
        for i, row in enumerate(reader, start=2):
            try:
                amount_str = str(row.get('amount', row.get('Amount', ''))).replace(',', '').strip()
                description = str(row.get('description', row.get('Description', ''))).strip()
                date_str = str(row.get('date', row.get('Date', ''))).strip()
                if not all([amount_str, description, date_str]):
                    errors.append(f'Row {i}: Missing required fields.')
                    continue
                from datetime import datetime
                for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y'):
                    try:
                        parsed_date = datetime.strptime(date_str, fmt).date()
                        break
                    except ValueError:
                        parsed_date = None
                if not parsed_date:
                    errors.append(f'Row {i}: Invalid date format.')
                    continue
                transactions.append({
                    'amount': float(amount_str),
                    'description': description,
                    'date': parsed_date,
                    'user': user,
                    'source': 'csv',
                })
            except (ValueError, KeyError) as e:
                errors.append(f'Row {i}: {str(e)}')
        return transactions, errors
