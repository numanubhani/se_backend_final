from rest_framework import serializers
from .models import (
    UserRegistration, CreatorProfile, MaleDetail, FemaleDetail,
    IdentityVerification, Gender, SkinTone, HairColor, AllowNameChoice, YesNo
)

# -------- Meta (dropdowns) ----------
class RegistrationMetaSerializer(serializers.Serializer):
    allow_name = serializers.ListField(child=serializers.CharField())
    genders = serializers.ListField(child=serializers.CharField())
    heights = serializers.ListField(child=serializers.CharField())
    weights = serializers.ListField(child=serializers.CharField())
    shoe_sizes = serializers.ListField(child=serializers.CharField())
    skin_tones = serializers.ListField(child=serializers.CharField())
    hair_colors = serializers.ListField(child=serializers.CharField())
    states = serializers.ListField(child=serializers.CharField())
    nationalities = serializers.ListField(child=serializers.CharField())
    male_body_types = serializers.ListField(child=serializers.CharField())
    male_penis_lengths = serializers.ListField(child=serializers.CharField())
    female_body_types = serializers.ListField(child=serializers.CharField())
    female_bust_sizes = serializers.ListField(child=serializers.CharField())
    milf = serializers.ListField(child=serializers.CharField())

# -------- Step 1 ----------
class UserRegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserRegistration
        fields = ["screen_name", "age_confirmed"]

# -------- Step 2 (shared) ----------
class CreatorProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreatorProfile
        exclude = ["id", "user", "created_at", "updated_at"]

# -------- Step 2A/2B ----------
class MaleDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaleDetail
        fields = ["body_type", "penis_length_label"]

class FemaleDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = FemaleDetail
        fields = ["body_type", "bust_size", "milf"]

# -------- Step 3 (upload) ----------
class IdentityVerificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = IdentityVerification
        fields = ["id_document", "additional_photo", "confirmed_18"]

# -------- Review payload ----------
class RegistrationReviewSerializer(serializers.Serializer):
    user = serializers.CharField()
    screen_name = serializers.CharField(allow_blank=True)
    creator = CreatorProfileSerializer(required=False)
    male = MaleDetailSerializer(required=False)
    female = FemaleDetailSerializer(required=False)
    verification = serializers.BooleanField()
