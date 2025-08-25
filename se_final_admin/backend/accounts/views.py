from rest_framework import generics, permissions
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView

from .serializers import (
    SignupSerializer,
    AdminLoginSerializer,
    AdminTokenObtainPairSerializer,
)


class SignupView(generics.CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(summary="Signup", tags=["Auth"])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class AdminTokenObtainPairView(TokenObtainPairView):
    """
    Admin Login (JWT). Role is enforced by AdminTokenObtainPairSerializer.
    """
    serializer_class = AdminTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        summary="Admin Login (email/password, role enforced)",
        request=AdminLoginSerializer,  # pre-validation schema
        tags=["Auth"],
    )
    def post(self, request, *args, **kwargs):
        # pre-validate with light serializer (gives cleaner 400s)
        s = AdminLoginSerializer(data=request.data, context={"request": request})
        s.is_valid(raise_exception=True)
        # then delegate to JWT to produce tokens
        return super().post(request, *args, **kwargs)


class UserTokenObtainPairView(TokenObtainPairView):
    """Frontend users (User/Contributor) login – no admin role check."""
    permission_classes = [permissions.AllowAny]
    # default TokenObtainPairSerializer is fine
    pass
