from rest_framework import permissions
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from .models import Alert
from .serializers import AlertSerializer


def api_response(data=None, message='Success', status_code=200):
    return Response({'data': data, 'message': message, 'status': status_code},
                    status=status_code)


class AlertListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        alerts = Alert.objects.filter(user=request.user, is_read=False)
        serializer = AlertSerializer(alerts, many=True)
        return api_response(serializer.data, 'Alerts retrieved.', 200)


class AlertReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            alert = Alert.objects.get(pk=pk, user=request.user)
            alert.is_read = True
            alert.save()
            return api_response(AlertSerializer(alert).data, 'Alert marked as read.', 200)
        except Alert.DoesNotExist:
            return api_response(None, 'Alert not found.', 404)


class AlertReadAllView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        Alert.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return api_response(None, 'All alerts marked as read.', 200)
