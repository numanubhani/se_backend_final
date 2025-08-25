from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL

class YesNo(models.TextChoices):
    YES = "YES", "Yes"
    NO  = "NO", "No"

class Gender(models.TextChoices):
    MALE   = "MALE", "Male"
    FEMALE = "FEMALE", "Female"
    OTHER  = "OTHER", "Other"

class SkinTone(models.TextChoices):
    LIGHT  = "LIGHT", "Light"
    MEDIUM = "MEDIUM", "Medium"
    DARK   = "DARK", "Dark"

class HairColor(models.TextChoices):
    BLONDE = "BLONDE", "Blonde"
    BROWN  = "BROWN", "Brown"
    BLACK  = "BLACK", "Black"
    RED    = "RED", "Red"
    AUBURN = "AUBURN", "Auburn"
    DIRTY_BLONDE = "DIRTY_BLONDE", "Dirty Blonde"
    STRAWBERRY_BLONDE = "STRAWBERRY_BLONDE", "Strawberry Blonde"
    OTHER  = "OTHER", "Other"

class AllowNameChoice(models.TextChoices):
    ALLOW = "ALLOW", "Allow Name in Search"
    PRIVATE = "PRIVATE", "Keep Name Private"

# Step 1: user registration details (screen name + 18+)
class UserRegistration(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="registration")
    screen_name = models.CharField(max_length=120, blank=True)
    age_confirmed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Step 2: contributor shared details
class CreatorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="creator_profile")
    allow_name = models.CharField(max_length=10, choices=AllowNameChoice.choices)
    screen_name = models.CharField(max_length=120, blank=True)
    dob = models.DateField()
    phone_cc = models.CharField(max_length=8, default="us +1")
    phone_number = models.CharField(max_length=32)
    country = models.CharField(max_length=64)     # e.g. United States
    state = models.CharField(max_length=64, blank=True)  # optional
    nationality = models.CharField(max_length=64, blank=True)  # optional
    occupation = models.CharField(max_length=128, blank=True)  # optional

    gender = models.CharField(max_length=8, choices=Gender.choices)
    height_label = models.CharField(max_length=8)   # e.g. 5'11", <4", >7"
    weight_lbs = models.PositiveIntegerField()
    shoe_size = models.CharField(max_length=8)      # e.g. 8.5, >20
    skin_tone = models.CharField(max_length=10, choices=SkinTone.choices)
    hair_color = models.CharField(max_length=20, choices=HairColor.choices)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Step 2A (male specific)
class MaleDetail(models.Model):
    creator = models.OneToOneField(CreatorProfile, on_delete=models.CASCADE, related_name="male_detail")
    body_type = models.CharField(max_length=32)  # Short & Fit, Athletic/Avg, ...
    penis_length_label = models.CharField(max_length=8)  # <4", 4-5.5", ... 10+"

# Step 2B (female specific)
class FemaleDetail(models.Model):
    creator = models.OneToOneField(CreatorProfile, on_delete=models.CASCADE, related_name="female_detail")
    body_type = models.CharField(max_length=32)
    bust_size = models.CharField(max_length=8)  # A, B, C, D, DD/E, DDD/F, >DDD
    milf = models.CharField(max_length=3, choices=YesNo.choices, default=YesNo.NO)

# Step 3: age & identity verification upload
def id_upload_path(instance, filename):
    return f"ids/user_{instance.user_id}/{filename}"

class IdentityVerification(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="id_verification")
    id_document = models.FileField(upload_to=id_upload_path)
    additional_photo = models.FileField(upload_to=id_upload_path, blank=True, null=True)
    confirmed_18 = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)  # future manual review
