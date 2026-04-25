from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import SavingsGoal
from .serializers import SavingsGoalSerializer, ContributeSerializer


def api_response(data=None, message='Success', status_code=200):
    return Response({'data': data, 'message': message, 'status': status_code},
                    status=status_code)


class SavingsGoalViewSet(viewsets.ModelViewSet):
    serializer_class = SavingsGoalSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SavingsGoal.objects.filter(user=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return api_response(serializer.data, 'Goals retrieved.', 200)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return api_response(serializer.data, 'Goal retrieved.', 200)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            instance = serializer.save()
            return api_response(
                SavingsGoalSerializer(instance).data,
                'Goal created.', 201
            )
        return api_response(serializer.errors, 'Validation failed.', 400)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return api_response(serializer.data, 'Goal updated.', 200)
        return api_response(serializer.errors, 'Validation failed.', 400)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.delete()
        return api_response(None, 'Goal deleted.', 200)

    @action(detail=True, methods=['post'], url_path='contribute')
    def contribute(self, request, pk=None):
        """Add money toward a savings goal."""
        goal = self.get_object()
        serializer = ContributeSerializer(data=request.data)
        if not serializer.is_valid():
            return api_response(serializer.errors, 'Validation failed.', 400)

        amount = serializer.validated_data['amount']
        goal.current_amount += amount

        if goal.current_amount >= goal.target_amount:
            goal.is_completed = True

        goal.save()
        return api_response(
            SavingsGoalSerializer(goal).data,
            f'${amount} contributed to {goal.name}!', 200
        )
