# profiles/urls.py
from django.urls import path
from .views import (
    RegistrationMetaView,
    UserRegistrationCreateUpdateView,
    CreatorProfileCreateUpdateView,
    CreatorMaleDetailView,
    CreatorFemaleDetailView,
    IdentityVerificationUploadView,
    RegistrationReviewView,
    RegistrationCompleteLaterView,
)

urlpatterns = [
    path("registration/meta/", RegistrationMetaView.as_view()),
    path("registration/user/", UserRegistrationCreateUpdateView.as_view()),
    path("registration/creator/", CreatorProfileCreateUpdateView.as_view()),
    path("registration/creator/male/", CreatorMaleDetailView.as_view()),
    path("registration/creator/female/", CreatorFemaleDetailView.as_view()),
    path("registration/verify-id/", IdentityVerificationUploadView.as_view()),
    path("registration/review/", RegistrationReviewView.as_view()),
    path("registration/complete/", RegistrationCompleteLaterView.as_view()),
]
