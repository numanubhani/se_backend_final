from django.urls import path
from .views import (
    DashboardMetricsView,
    PendingContributorsView,
    ApproveCreatorView,
    RejectCreatorView,
)

urlpatterns = [
    path("metrics/", DashboardMetricsView.as_view(), name="dashboard-metrics"),

    # Creator Validation
    path("creators/pending/", PendingContributorsView.as_view(), name="creators-pending"),
    path("creators/<int:pk>/approve/", ApproveCreatorView.as_view(), name="creator-approve"),
    path("creators/<int:pk>/reject/", RejectCreatorView.as_view(), name="creator-reject"),
]
