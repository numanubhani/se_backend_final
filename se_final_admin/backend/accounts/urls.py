from django.urls import path
from .views import SignupView, AdminTokenObtainPairView, UserTokenObtainPairView

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("login/", AdminTokenObtainPairView.as_view(), name="admin-login"),       # admin-only
    path("user/login/", UserTokenObtainPairView.as_view(), name="user-login"),    # frontend users
]
