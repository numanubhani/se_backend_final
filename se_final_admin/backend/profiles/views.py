from rest_framework import permissions, views, generics, status
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from django.contrib.auth import get_user_model

from .serializers import (
    RegistrationMetaSerializer, UserRegistrationSerializer, CreatorProfileSerializer,
    MaleDetailSerializer, FemaleDetailSerializer, IdentityVerificationSerializer,
    RegistrationReviewSerializer,
)
from .models import (
    UserRegistration, CreatorProfile, MaleDetail, FemaleDetail, IdentityVerification,
    Gender, SkinTone, HairColor, AllowNameChoice, YesNo,
)

User = get_user_model()

class IsAuth(permissions.IsAuthenticated):
    pass

# ---------- Meta ----------
class RegistrationMetaView(views.APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(summary="Meta options for dropdowns", responses=RegistrationMetaSerializer, tags=["Meta"])
    def get(self, request):
        heights = ["<4\""] + [f"{i}'" for i in range(4,8)] + [">7\""]  # simple labels
        weights = ["<100"] + [str(i) for i in range(100, 300)] + [">=300"]
        shoe = ["0.5"] + [str(x/2) for x in range(2, 40)] + [">20"]
        states = ["Alabama","Alaska","Arizona","Arkansas","California","Colorado","Connecticut",
                  "Delaware","District of Columbia","Florida","Georgia","Hawaii","Idaho",
                  "Illinois","Indiana","Iowa","Kansas","Kentucky","Louisiana"]  # truncate list; expand later
        nationalities = ["American","Afghan","Albanian","Algerian","Andorran","Angolan"]  # sample; expand later
        male_body = ["Short & Fit","Short & Broad","Athletic/Avg","Tall & Fit","Big & Tall"]
        male_len = ['<4"', '4-5.5"', '6-7.5"', '8-9.5"', '10+"']
        female_body = ["Petite","Slim","Athletic","Curvy","Plus"]
        female_bust = ["A","B","C","D","DD/E","DDD/F",">DDD"]

        data = {
            "allow_name": [c.label for c in AllowNameChoice],
            "genders": [g.label for g in Gender],
            "heights": heights,
            "weights": weights,
            "shoe_sizes": shoe,
            "skin_tones": [s.label for s in SkinTone],
            "hair_colors": [h.label for h in HairColor],
            "states": states,
            "nationalities": nationalities,
            "male_body_types": male_body,
            "male_penis_lengths": male_len,
            "female_body_types": female_body,
            "female_bust_sizes": female_bust,
            "milf": [y.label for y in YesNo],
        }
        return Response(data)

# ---------- Step 1 ----------
class UserRegistrationCreateUpdateView(generics.CreateAPIView, generics.UpdateAPIView):
    permission_classes = [IsAuth]
    serializer_class = UserRegistrationSerializer

    @extend_schema(summary="Save user registration (screen name + 18+)", tags=["Registration"])
    def post(self, request):
        obj, _ = UserRegistration.objects.get_or_create(user=request.user)
        ser = self.serializer_class(instance=obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_200_OK)

# ---------- Step 2 (shared) ----------
class CreatorProfileCreateUpdateView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Create/update shared creator details", request=CreatorProfileSerializer, tags=["Registration"])
    def post(self, request):
        obj, _ = CreatorProfile.objects.get_or_create(user=request.user)
        ser = CreatorProfileSerializer(instance=obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_200_OK)

# ---------- Step 2A/2B ----------
class CreatorMaleDetailView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Save male specific details", request=MaleDetailSerializer, tags=["Registration"])
    def post(self, request):
        creator = CreatorProfile.objects.get(user=request.user)
        obj, _ = MaleDetail.objects.get_or_create(creator=creator)
        ser = MaleDetailSerializer(instance=obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

class CreatorFemaleDetailView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Save female specific details", request=FemaleDetailSerializer, tags=["Registration"])
    def post(self, request):
        creator = CreatorProfile.objects.get(user=request.user)
        obj, _ = FemaleDetail.objects.get_or_create(creator=creator)
        ser = FemaleDetailSerializer(instance=obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

# ---------- Step 3 (upload & confirm 18+) ----------
class IdentityVerificationUploadView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Upload ID and confirm 18+", request=IdentityVerificationSerializer, tags=["Registration"])
    def post(self, request):
        obj, _ = IdentityVerification.objects.get_or_create(user=request.user)
        ser = IdentityVerificationSerializer(instance=obj, data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response({"detail": "Uploaded"}, status=status.HTTP_200_OK)

# ---------- Review ----------
class RegistrationReviewView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Review all entered registration details", responses=RegistrationReviewSerializer, tags=["Registration"])
    def get(self, request):
        u = request.user
        reg = getattr(u, "registration", None)
        creator = getattr(u, "creator_profile", None)
        male = getattr(creator, "male_detail", None) if creator else None
        female = getattr(creator, "female_detail", None) if creator else None
        verification_ok = getattr(u, "id_verification", None) is not None

        payload = {
            "user": u.email,
            "screen_name": reg.screen_name if reg else "",
            "creator": CreatorProfileSerializer(creator).data if creator else None,
            "male": MaleDetailSerializer(male).data if male else None,
            "female": FemaleDetailSerializer(female).data if female else None,
            "verification": verification_ok,
        }
        return Response(payload)

# ---------- Complete Later ----------
class RegistrationCompleteLaterView(views.APIView):
    permission_classes = [IsAuth]

    @extend_schema(summary="Mark flow complete & let frontend redirect to login", tags=["Registration"])
    def post(self, request):
        # backend-wise we don't need anything; just respond OK
        return Response({"detail": "Registration saved. You can login now."})
