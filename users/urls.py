from django.urls import path 
from .views import UserSignupView, LoginView, SendOTPView,VerifyOTPView,AdminLoginView,AdminDashboardView,RefreshTokenView,LogoutView,ForgotPasswordView
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("signup/",UserSignupView.as_view(),name="signup"),
    path("login/",LoginView.as_view(),name="login"),
    path("send-otp/",SendOTPView.as_view(),name="send-otp"),
    path("verify-otp/",VerifyOTPView.as_view(),name='verify-otp'),
    path('admin/login/',AdminLoginView.as_view()),
    path('admin/dashboard/',AdminDashboardView.as_view()),
    path('refresh/',RefreshTokenView.as_view()),
    path('logout/',LogoutView.as_view()),
    path('forgot-password/',ForgotPasswordView.as_view()),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
