from rest_framework import status
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserProfileSerializer,
    TokenResponseSerializer,
)
from .models import User


def api_response(data=None, message='Success', status_code=200):
    return Response({
        'data': data,
        'message': message,
        'status': status_code,
    }, status=status_code)


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            serializer = UserRegistrationSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.save()
                tokens = TokenResponseSerializer.get_tokens(user)
                return api_response(tokens, 'Registration successful.', 201)
            return api_response(serializer.errors, 'Validation failed.', 400)
        except Exception as e:
            return api_response(None, f"Error: {str(e)} | {type(e).__name__}", 500)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            serializer = UserLoginSerializer(data=request.data)
            if serializer.is_valid():
                user = serializer.validated_data['user']
                tokens = TokenResponseSerializer.get_tokens(user)
                return api_response(tokens, 'Login successful.', 200)
            return api_response(serializer.errors, 'Login failed.', 401)
        except Exception as e:
            return api_response(None, f"Error: {str(e)} | {type(e).__name__}", 500)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return api_response(None, 'Logout successful.', 200)
        except Exception as e:
            return api_response(str(e), 'Logout failed.', 400)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserProfileSerializer(request.user)
        return api_response(serializer.data, 'Profile retrieved.', 200)

    def patch(self, request):
        serializer = UserProfileSerializer(
            request.user, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return api_response(serializer.data, 'Profile updated.', 200)
        return api_response(serializer.errors, 'Update failed.', 400)
