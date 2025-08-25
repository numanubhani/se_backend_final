# backend/dashboard/views.py
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.db.models import Sum, Q
from .serializers import ContributorListItemSerializer, RejectSerializer


from rest_framework import permissions, views, generics, status, serializers
from rest_framework.response import Response

from drf_spectacular.utils import extend_schema, OpenApiParameter

from .models import Contributor, WalletDeposit, ContentFlag
from .serializers import ContributorListItemSerializer, RejectSerializer  # make sure these exist

User = get_user_model()


# -------------------- Permissions --------------------
class IsAdminJWT(permissions.BasePermission):
    """Allow only authenticated ADMIN role users."""
    def has_permission(self, request, view):
        u = request.user
        return bool(u and u.is_authenticated and getattr(u, "role", "") == "ADMIN")


# -------------------- Schema Serializers (for docs) --------------------
class MetricsSerializer(serializers.Serializer):
    period = serializers.CharField()
    contributors_joined = serializers.IntegerField()
    users_joined = serializers.IntegerField()
    wallet_deposits = serializers.FloatField()
    content_flags = serializers.IntegerField()


class MessageSerializer(serializers.Serializer):
    detail = serializers.CharField()


# -------------------- Dashboard metrics --------------------
class DashboardMetricsView(views.APIView):
    permission_classes = [IsAdminJWT]

    @extend_schema(
        summary="Admin Dashboard Metrics",
        tags=["Dashboard"],
        parameters=[
            OpenApiParameter(
                name="period",
                description="Stats period. Options: `daily` (default) or `weekly`.",
                required=False,
                type=str,
            ),
        ],
        responses={200: MetricsSerializer},
    )
    def get(self, request):
        period = (request.query_params.get("period") or "daily").lower()
        now = timezone.now()
        if period == "weekly":
            since = now - timedelta(days=7)
        else:
            # default: today's midnight
            since = now.replace(hour=0, minute=0, second=0, microsecond=0)

        contributors = Contributor.objects.filter(created_at__gte=since).count()
        users_joined = User.objects.filter(date_joined__gte=since).count()
        wallet_deposits = (
            WalletDeposit.objects.filter(created_at__gte=since).aggregate(total=Sum("amount"))["total"] or 0
        )
        content_flags = ContentFlag.objects.filter(created_at__gte=since).count()

        return Response(
            {
                "period": period,
                "contributors_joined": contributors,
                "users_joined": users_joined,
                "wallet_deposits": float(wallet_deposits),
                "content_flags": content_flags,
            },
            status=status.HTTP_200_OK,
        )


# -------------------- Creator Validation --------------------
class PendingContributorsView(generics.ListAPIView):
    """
    List of pending creators for admin review.
    """
    permission_classes = [IsAdminJWT]
    serializer_class = ContributorListItemSerializer

    @extend_schema(
        summary="List pending creators",
        tags=["Creator Validation"],
        parameters=[
            OpenApiParameter(
                name="search",
                description="Search by name/username/email (icontains).",
                required=False,
                type=str,
            )
        ],
        responses={200: ContributorListItemSerializer(many=True)},
    )
    def get_queryset(self):
        q = (self.request.query_params.get("search") or "").strip()
        qs = (
            Contributor.objects.filter(status=Contributor.Status.PENDING)
            .select_related("user")
            .order_by("-created_at")
        )
        if q:
            qs = qs.filter(
                Q(display_name__icontains=q)
                | Q(user__username__icontains=q)
                | Q(user__email__icontains=q)
            )
        return qs


class ApproveCreatorView(views.APIView):
    permission_classes = [IsAdminJWT]

    @extend_schema(
        summary="Approve a pending creator",
        tags=["Creator Validation"],
        responses={
            200: MessageSerializer,
            400: MessageSerializer,
            404: MessageSerializer,
        },
    )
    def post(self, request, pk: int):
        try:
            c = Contributor.objects.select_related("user").get(pk=pk)
        except Contributor.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        if c.status == Contributor.Status.APPROVED:
            return Response({"detail": "Already approved."}, status=status.HTTP_400_BAD_REQUEST)

        c.status = Contributor.Status.APPROVED
        c.approved_at = timezone.now()
        c.approved_by = request.user
        c.rejected_at = None
        c.rejection_reason = ""
        c.save(
            update_fields=[
                "status",
                "approved_at",
                "approved_by",
                "rejected_at",
                "rejection_reason",
                "updated_at",
            ]
        )
        return Response({"detail": "Approved."}, status=status.HTTP_200_OK)


class RejectCreatorView(views.APIView):
    permission_classes = [IsAdminJWT]

    @extend_schema(
        summary="Reject a pending creator",
        tags=["Creator Validation"],
        request=RejectSerializer,
        responses={
            200: MessageSerializer,
            400: MessageSerializer,
            404: MessageSerializer,
        },
    )
    def post(self, request, pk: int):
        try:
            c = Contributor.objects.select_related("user").get(pk=pk)
        except Contributor.DoesNotExist:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        s = RejectSerializer(data=request.data)
        s.is_valid(raise_exception=True)

        if c.status == Contributor.Status.REJECTED:
            return Response({"detail": "Already rejected."}, status=status.HTTP_400_BAD_REQUEST)

        c.status = Contributor.Status.REJECTED
        c.rejected_at = timezone.now()
        c.rejection_reason = s.validated_data.get("reason", "")
        c.approved_at = None
        c.approved_by = None
        c.save(
            update_fields=[
                "status",
                "rejected_at",
                "rejection_reason",
                "approved_at",
                "approved_by",
                "updated_at",
            ]
        )
        return Response({"detail": "Rejected."}, status=status.HTTP_200_OK)
