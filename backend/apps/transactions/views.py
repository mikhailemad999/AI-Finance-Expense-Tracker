import logging
from rest_framework import viewsets, permissions, status, parsers
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as filters
from .models import Transaction
from .serializers import TransactionSerializer, CSVImportSerializer

logger = logging.getLogger(__name__)


def api_response(data=None, message='Success', status_code=200):
    return Response({'data': data, 'message': message, 'status': status_code},
                    status=status_code)


class TransactionFilter(filters.FilterSet):
    date_from = filters.DateFilter(field_name='date', lookup_expr='gte')
    date_to = filters.DateFilter(field_name='date', lookup_expr='lte')
    min_amount = filters.NumberFilter(field_name='amount', lookup_expr='gte')
    max_amount = filters.NumberFilter(field_name='amount', lookup_expr='lte')
    is_anomaly = filters.BooleanFilter(field_name='is_anomaly')
    source = filters.CharFilter(field_name='source')

    class Meta:
        model = Transaction
        fields = ['category', 'source', 'is_anomaly', 'date_from', 'date_to',
                  'min_amount', 'max_amount']


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TransactionFilter
    search_fields = ['description', 'ai_category', 'notes']
    ordering_fields = ['date', 'amount', 'created_at']
    ordering = ['-date']

    def get_queryset(self):
        return Transaction.objects.filter(
            user=self.request.user
        ).select_related('category')

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            paged = self.get_paginated_response(serializer.data)
            return api_response(paged.data, 'Transactions retrieved.', 200)
        serializer = self.get_serializer(queryset, many=True)
        return api_response(serializer.data, 'Transactions retrieved.', 200)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return api_response(serializer.data, 'Transaction retrieved.', 200)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()
            return api_response(
                TransactionSerializer(instance, context={'request': request}).data,
                'Transaction created. AI pipeline running.',
                201,
            )
        return api_response(serializer.errors, 'Validation failed.', 400)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return api_response(serializer.data, 'Transaction updated.', 200)
        return api_response(serializer.errors, 'Validation failed.', 400)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return api_response(None, 'Transaction deleted.', 200)

    @action(
        detail=False, methods=['post'],
        url_path='import',
        parser_classes=[parsers.MultiPartParser, parsers.FormParser],
    )
    def import_csv(self, request):
        """Upload CSV → bulk import with AI classification."""
        serializer = CSVImportSerializer(data=request.data)
        if not serializer.is_valid():
            return api_response(serializer.errors, 'Validation failed.', 400)

        csv_file = serializer.validated_data['file']
        transactions_data, errors = serializer.parse_csv(csv_file, request.user)

        created_count = 0
        for tx_data in transactions_data:
            try:
                Transaction.objects.create(**tx_data)
                created_count += 1
            except Exception as e:
                errors.append(str(e))

        return api_response(
            {'imported': created_count, 'errors': errors},
            f'Imported {created_count} transactions.',
            201,
        )

    @action(detail=False, methods=['get'], url_path='export')
    def export(self, request):
        """Export transactions as CSV, PDF, or Excel."""
        fmt = request.query_params.get('format', 'csv').lower()
        month = request.query_params.get('month')
        year = request.query_params.get('year')

        month = int(month) if month else None
        year = int(year) if year else None

        from .exports import export_csv, export_pdf, export_xlsx

        if fmt == 'pdf':
            return export_pdf(request.user, month, year)
        elif fmt == 'xlsx':
            return export_xlsx(request.user, month, year)
        else:
            return export_csv(request.user, month, year)
