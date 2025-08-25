from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User


class SignupSerializer(serializers.ModelSerializer):
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "confirm_password", "role"]
        extra_kwargs = {"password": {"write_only": True}}

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match."})
        if attrs.get("role") not in (User.Role.ADMIN, User.Role.USER):
            raise serializers.ValidationError({"role": "Invalid role."})
        return attrs

    def create(self, validated):
        validated.pop("confirm_password")
        return User.objects.create_user(**validated)


class AdminLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email, password = attrs.get("email"), attrs.get("password")
        user = authenticate(request=self.context.get("request"), email=email, password=password)
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        if user.role != User.Role.ADMIN:
            raise serializers.ValidationError("Admin role required.")
        attrs["user"] = user
        return attrs


class AdminTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Admin-only JWT login serializer. Allows tokens ONLY if user.role == 'ADMIN'.
    """
    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        if getattr(user, "role", "") != "ADMIN":
            raise AuthenticationFailed("Admin only endpoint.", code="admin_only")
        return data
