# backend/dashboard/serializers.py
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from .models import Contributor


class ContributorListItemSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    profile = serializers.CharField(source="avatar_url", allow_blank=True)

    class Meta:
        model = Contributor
        fields = ["id", "profile", "name", "email", "status", "created_at"]

    @extend_schema_field(str)
    def get_name(self, obj) -> str:
        # display_name → username → email prefix
        return obj.display_name or obj.user.username or obj.user.email.split("@")[0]

    @extend_schema_field(str)
    def get_email(self, obj) -> str:
        return obj.user.email


class RejectSerializer(serializers.Serializer):
    """
    Simple payload for rejecting a contributor from Admin side.
    """
    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=255,
        help_text="Optional rejection reason to show in admin logs/notifications.",
    )
