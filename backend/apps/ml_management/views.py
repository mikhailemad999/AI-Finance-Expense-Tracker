from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import MLModel
from .tasks import train_user_models


def api_response(data=None, message='Success', status_code=200):
    return Response({'data': data, 'message': message, 'status': status_code},
                    status=status_code)


class TrainView(APIView):
    """POST /api/ml/train/ — kick off async model training."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        task = train_user_models.delay(request.user.id)
        return api_response(
            {'task_id': str(task.id)},
            'Training started. Check /api/ml/status/ for progress.',
            202,
        )


class StatusView(APIView):
    """GET /api/ml/status/ — check training status for all model types."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        models = MLModel.objects.filter(user=request.user)
        data = []
        for m in models:
            data.append({
                'model_type': m.model_type,
                'status': m.status,
                'accuracy': m.accuracy,
                'trained_at': m.trained_at.isoformat() if m.trained_at else None,
                'error_message': m.error_message,
            })
        return api_response(data, 'ML status retrieved.', 200)
