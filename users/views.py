import random

from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from utils.auth0 import verify_auth0_token
from utils.rename_file import rename_uploaded_file
# Create your views here.
from .serializers import SignupSerializer
from .models import User, OTPVerification
from datetime import timedelta
from django.utils import timezone
from utils.otp import generate_otp
from django.contrib.auth import authenticate
from utils.jwt import create_auth_response
from rest_framework.parsers import MultiPartParser, FormParser
from patient.serializer import PatientSerializer
import json
from therapist.serializer import TherapistSerializer
from rest_framework.permissions import IsAuthenticated,AllowAny
from therapist.models import Therapist
from appointment.models import Appointment
from messaging.models import Message
from review.models import Review
from users.authentication import CustomJWTAuthentication
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from therapist.services import create_default_availability
from .services.email_service import send_otp_email
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
# class UserSignupView(APIView):
#     permission_classes = [AllowAny]
#     parser_classes=[MultiPartParser,FormParser]
#     def post(self, request):

#         serializer = SignupSerializer(data=request.data)

#         if not serializer.is_valid():
#             return Response(
#                 serializer.errors,
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         data = serializer.validated_data
#         auth_provider = data.get("auth_provider", "LOCAL")

#         #########################################################
#         # LOCAL SIGNUP
#         #########################################################

#         if auth_provider == "LOCAL":

#             email = data["email"]

#             if User.objects.filter(email=email).exists():
#                 return Response(
#                     {
#                         "success": False,
#                         "message": "User with this email already exists.",
#                     },
#                     status=status.HTTP_409_CONFLICT,
#                 )

#             otp = request.data.get("otp")

#             if not otp:
#                 return Response(
#                     {
#                         "success": False,
#                         "message": "OTP is required.",
#                     },
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             otp_obj = OTPVerification.objects.filter(
#                 email=email,
#                 otp=otp,
#                 is_used=False,
#             ).first()

#             if not otp_obj:
#                 return Response(
#                     {
#                         "success": False,
#                         "message": "Invalid OTP.",
#                     },
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             otp_obj.delete()

#             user = serializer.save(
#                 is_verified=True,
#             )

#         #########################################################
#         # AUTH0 SIGNUP
#         #########################################################

#         else:

#             auth0_user = verify_auth0_token(request)

#             auth0_id = auth0_user["sub"]
#             email = auth0_user["email"]

#             existing_user = User.objects.filter(email=email).first()

#             # Existing verified user -> Login
#             if existing_user:

#                 if existing_user.is_verified:

#                     if existing_user.auth_provider != "AUTH0":
#                         existing_user.auth_provider = "AUTH0"

#                     if not existing_user.auth0_id:
#                         existing_user.auth0_id = auth0_id

#                     existing_user.save()

#                     return create_auth_response(
#                         user=existing_user,
#                         message="Login successful.",
#                         success=True,
#                         status_code=status.HTTP_200_OK,
#                     )

#                 return Response(
#                     {
#                         "success": False,
#                         "message": "Please verify your account first.",
#                     },
#                     status=status.HTTP_400_BAD_REQUEST,
#                 )

#             user = serializer.save(
#                 auth_provider="AUTH0",
#                 auth0_id=auth0_id,
#                 email=email,
#                 first_name=auth0_user.get("given_name", ""),
#                 last_name=auth0_user.get("family_name", ""),
#                 profile_image=auth0_user.get("picture"),
#                 is_verified=True,
#             )

#         #########################################################
#         # CREATE PATIENT PROFILE
#         #########################################################

#         patient_data = {
#             "emergency_contact_name": request.data.get("emergency_contact_name"),
#             "emergency_contact_phone": request.data.get("emergency_contact_phone"),
#             "profile_image": request.FILES.get("profile_image"),
#             "occupation": request.data.get("occupation"),
#             "marital_status": request.data.get("marital_status"),
#             "employment_status": request.data.get("employment_status"),
#             "medical_conditions": request.data.get("medical_conditions"),
#             "medications": request.data.get("medications"),
#             "allergies": request.data.get("allergies"),
#             "mental_health_history": request.data.get("mental_health_history"),
#             "therapy_goals": request.data.get("therapy_goals"),
#             "preferred_language": request.data.get("preferred_language"),
#         }

#         patient_serializer = PatientSerializer(data=patient_data)

#         if patient_serializer.is_valid():
#             patient_serializer.save(user=user)
#         else:
#             user.delete()
#             return Response(
#                 patient_serializer.errors,
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         #########################################################
#         # LOGIN USER
#         #########################################################

#         return create_auth_response(
#             user=user,
#             message="Signup successful.",
#             success=True,
#             status_code=status.HTTP_201_CREATED,
#         )


def parse_json_field(val):
    """Helper to parse JSON string arrays sent via FormData."""
    if isinstance(val, str):
        try:
            return json.loads(val)
        except (ValueError, TypeError):
            return []
    return val if isinstance(val, list) else []


class UserSignupView(APIView):
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        print(request.FILES);
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        auth_provider = data.get("auth_provider", "LOCAL")

        #########################################################
        # LOCAL SIGNUP
        #########################################################
        if auth_provider == "LOCAL":
            email = data["email"]

            if User.objects.filter(email=email).exists():
                return Response(
                    {
                        "success": False,
                        "message": "User with this email already exists.",
                    },
                    status=status.HTTP_409_CONFLICT,
                )

            otp = request.data.get("otp")

            if not otp:
                return Response(
                    {
                        "success": False,
                        "message": "OTP is required.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            otp_obj = OTPVerification.objects.filter(
                email=email,
                otp=otp,
                is_used=False,
            ).first()

            if not otp_obj:
                return Response(
                    {
                        "success": False,
                        "message": "Invalid OTP.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            otp_obj.delete()

            user = serializer.save(is_verified=True)
            print(serializer.validated_data)

        #########################################################
        # AUTH0 SIGNUP
        #########################################################
        else:
            auth0_user = verify_auth0_token(request)
            auth0_id = auth0_user["sub"]
            email = auth0_user["email"]

            existing_user = User.objects.filter(email=email).first()

            # Existing verified user -> Login
            if existing_user:
                if existing_user.is_verified:
                    if existing_user.auth_provider != "AUTH0":
                        existing_user.auth_provider = "AUTH0"

                    if not existing_user.auth0_id:
                        existing_user.auth0_id = auth0_id

                    existing_user.save()

                    return create_auth_response(
                        user=existing_user,
                        message="Login successful.",
                        success=True,
                        status_code=status.HTTP_200_OK,
                    )

                return Response(
                    {
                        "success": False,
                        "message": "Please verify your account first.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            user = serializer.save(
                auth_provider="AUTH0",
                auth0_id=auth0_id,
                email=email,
                first_name=auth0_user.get("given_name", ""),
                last_name=auth0_user.get("family_name", ""),
                profile_image=auth0_user.get("picture"),
                is_verified=True,
            )

        #########################################################
        # CREATE PATIENT OR THERAPIST PROFILE
        #########################################################
        role = user.role or request.data.get("role", "USER")

        if role == "THERAPIST":
            certificate=rename_uploaded_file(request.FILES.get("certificate"))
            
            resume= rename_uploaded_file(request.FILES.get("resume"))
            therapist_data = {
                "title": request.data.get("title", "Dr."),
                "license_number": request.data.get("license_number"),
                "years_of_experience": request.data.get("years_of_experience"),
                "specialization": parse_json_field(request.data.get("specialization")),
                "qualifications": parse_json_field(request.data.get("qualifications")),
                "languages": parse_json_field(request.data.get("languages")),
                "consultation_fee": request.data.get("consultation_fee"),
                "hospital": request.data.get("hospital"),
                "clinic_address": request.data.get("clinic_address"),
                "biography": request.data.get("biography"),
                "certificate": certificate,
                "resume": resume,
            }

            profile_serializer = TherapistSerializer(data=therapist_data)

        else:  # USER
            profile_image=request.FILES.get("profile_image")
            profile_image=rename_uploaded_file(profile_image)
            patient_data = {
                "emergency_contact_name": request.data.get("emergency_contact_name"),
                "emergency_contact_phone": request.data.get("emergency_contact_phone"),
                "profile_image": profile_image,
                "occupation": request.data.get("occupation"),
                "marital_status": request.data.get("marital_status"),
                "employment_status": request.data.get("employment_status"),
                "medical_conditions": request.data.get("medical_conditions"),
                "medications": request.data.get("medications"),
                "allergies": request.data.get("allergies"),
                "mental_health_history": request.data.get("mental_health_history"),
                "therapy_goals": request.data.get("therapy_goals"),
                "preferred_language": request.data.get("preferred_language"),
            }

            profile_serializer = PatientSerializer(data=patient_data)

        if profile_serializer.is_valid():
            profile= profile_serializer.save(user=user)
            if role == "THERAPIST":
                create_default_availability(profile)
        else:
            user.delete()  # Rollback user creation if profile creation fails
            return Response(
                profile_serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        #########################################################
        # LOGIN / RESPONSE
        #########################################################
        return create_auth_response(
            user=user,
            message="Signup successful.",
            success=True,
            status_code=status.HTTP_201_CREATED,
        )




class SendOTPView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")
        otp_type = request.data.get(
            "otp_type",
            "CREATE_ACCOUNT",
        )

        # --------------------------------
        # Validate email
        # --------------------------------

        if not email:
            return Response(
                {
                    "success": False,
                    "message": "Email is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        email = email.strip().lower()

        # --------------------------------
        # Validate OTP type
        # --------------------------------

        allowed_types = [
            "CREATE_ACCOUNT",
            "CHANGE_PASSWORD",
            "FORGOT_PASSWORD",
        ]

        if otp_type not in allowed_types:
            return Response(
                {
                    "success": False,
                    "message": "Invalid OTP type.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # --------------------------------
        # CREATE ACCOUNT
        # --------------------------------

        if otp_type == "CREATE_ACCOUNT":

            if User.objects.filter(
                email=email
            ).exists():

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Account with this email "
                            "already exists."
                        ),
                    },
                    status=status.HTTP_409_CONFLICT,
                )

        # --------------------------------
        # FORGOT PASSWORD
        # --------------------------------

        elif otp_type == "FORGOT_PASSWORD":

            if not User.objects.filter(
                email=email
            ).exists():

                return Response(
                    {
                        "success": False,
                        "message": (
                            "No account found with "
                            "this email."
                        ),
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

        # --------------------------------
        # CHANGE PASSWORD
        # --------------------------------

        elif otp_type == "CHANGE_PASSWORD":

            # This endpoint is public, so if you are
            # using it for logged-in users, you can
            # additionally require authentication here.

            if not User.objects.filter(
                email=email
            ).exists():

                return Response(
                    {
                        "success": False,
                        "message": (
                            "No account found with "
                            "this email."
                        ),
                    },
                    status=status.HTTP_404_NOT_FOUND,
                )

        # --------------------------------
        # Prevent OTP spam
        # --------------------------------

        recent_otp = OTPVerification.objects.filter(
            email=email,
            otp_type=otp_type,
            is_used=False,
            created_at__gte=(
                timezone.now()
                - timedelta(seconds=60)
            ),
        ).first()

        if recent_otp:

            return Response(
                {
                    "success": False,
                    "message": (
                        "OTP already sent. "
                        "Please wait 60 seconds."
                    ),
                },
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        # --------------------------------
        # Generate OTP
        # --------------------------------

        otp = generate_otp(email)

        # --------------------------------
        # Save OTP
        # --------------------------------

        OTPVerification.objects.create(
            email=email,
            otp=otp,
            otp_type=otp_type,
        )

        # --------------------------------
        # Send Email
        # --------------------------------

        try:

            send_otp_email(
                email=email,
                otp=otp,
                otp_type=otp_type,
            )

        except Exception as error:

            # If email sending fails, don't leave
            # an apparently valid OTP in the database.

            OTPVerification.objects.filter(
                email=email,
                otp=otp,
                otp_type=otp_type,
                is_used=False,
            ).delete()

            print(
                f"OTP email error: {error}"
            )

            return Response(
                {
                    "success": False,
                    "message": (
                        "Unable to send OTP. "
                        "Please try again later."
                    ),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # --------------------------------
        # Response
        # --------------------------------

        return Response(
            {
                "success": True,
                "message": "OTP sent successfully.",
                "email": email,
                "otp_type": otp_type,
            },
            status=status.HTTP_201_CREATED,
        )



 
 
 
 

class VerifyOTPView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        otp = request.data.get("otp")
        otp_type = request.data.get("otp_type", "CREATE_ACCOUNT")

        if not email or not otp:
            return Response(
                {
                    "success": False,
                    "message": "Email and OTP are required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        otp_obj = OTPVerification.objects.filter(
            email=email,
            otp=otp,
            otp_type=otp_type,
        ).first()

        if not otp_obj:
            return Response(
                {
                    "success": False,
                    "message": "Invalid OTP."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # OTP expires after 5 minutes
        if otp_obj.created_at < timezone.now() - timedelta(minutes=5):
            otp_obj.delete()

            return Response(
                {
                    "success": False,
                    "message": "OTP has expired."
                },
                status=status.HTTP_400_BAD_REQUEST
            )


        return Response(
            {
                "success": True,
                "message": "OTP verified successfully."
            },
            status=status.HTTP_200_OK
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        login_type = request.data.get("login", "USER").upper()

        # -----------------------------
        # Required fields
        # -----------------------------
        if not email or not password:
            return Response(
                {
                    "success": False,
                    "message": "Email and password required",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # -----------------------------
        # Validate login type
        # -----------------------------
        if login_type not in ["USER", "THERAPIST"]:
            return Response(
                {
                    "success": False,
                    "message": "Invalid login type",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # -----------------------------
        # Authenticate
        # -----------------------------
        user = authenticate(
            request,
            email=email,
            password=password,
        )

        if not user:
            return Response(
                {
                    "success": False,
                    "message": "Invalid credentials",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # -----------------------------
        # Check requested portal
        # -----------------------------

        # User/Patient portal
        if login_type == "USER":

            if user.role == "THERAPIST":
                return Response(
                    {
                        "success": False,
                        "message": "Therapist account cannot login from the user portal.",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        # Therapist portal
        elif login_type == "THERAPIST":

            if user.role != "THERAPIST":
                return Response(
                    {
                        "success": False,
                        "message": "This account is not a therapist account.",
                    },
                    status=status.HTTP_403_FORBIDDEN,
                )

        # -----------------------------
        # Login successful
        # -----------------------------
        return create_auth_response(
            user,
            message="Login Successfully",
            status_code=status.HTTP_200_OK,
            success=True,
        )
        

class AdminLoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")
        password = request.data.get("password")

        # -----------------------------
        # Validate fields
        # -----------------------------

        if not email or not password:
            return Response(
                {
                    "success": False,
                    "message": "Email and password are required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # -----------------------------
        # Authenticate
        # -----------------------------

        user = authenticate(
            request,
            email=email,
            password=password,
        )

        if not user:
            return Response(
                {
                    "success": False,
                    "message": "Invalid credentials.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        # -----------------------------
        # Check Admin Role
        # -----------------------------

        if user.role != "ADMIN":
            return Response(
                {
                    "success": False,
                    "message": "You do not have administrator access.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # -----------------------------
        # Check Active Account
        # -----------------------------

        if not user.is_active:
            return Response(
                {
                    "success": False,
                    "message": "Your account is inactive.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # -----------------------------
        # Admin Login Success
        # -----------------------------

        return create_auth_response(
            user=user,
            message="Admin login successful.",
            success=True,
            status_code=status.HTTP_200_OK,
        )



class AdminDashboardView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes=[CustomJWTAuthentication]
    

    def get(self, request):

        # --------------------------------
        # Check Admin
        # --------------------------------

        if request.user.role != "ADMIN":
            return Response(
                {
                    "success": False,
                    "message": "Admin access required.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # --------------------------------
        # USER STATISTICS
        # --------------------------------

        total_users = User.objects.filter(
            role="USER"
        ).count()

        total_therapists = User.objects.filter(
            role="THERAPIST"
        ).count()

        # --------------------------------
        # THERAPIST STATISTICS
        # --------------------------------

        pending_therapists = Therapist.objects.filter(
            verification_status="PENDING"
        ).count()

        approved_therapists = Therapist.objects.filter(
            verification_status="APPROVED"
        ).count()

        rejected_therapists = Therapist.objects.filter(
            verification_status="REJECTED"
        ).count()

        # --------------------------------
        # APPOINTMENT STATISTICS
        # --------------------------------

        total_appointments = Appointment.objects.count()

        pending_appointments = Appointment.objects.filter(
            status="PENDING"
        ).count()

        completed_appointments = Appointment.objects.filter(
            status="COMPLETED"
        ).count()

        cancelled_appointments = Appointment.objects.filter(
            status="CANCELLED"
        ).count()

        # --------------------------------
        # MESSAGE STATISTICS
        # --------------------------------

        total_messages = Message.objects.count()

        # --------------------------------
        # REVIEW STATISTICS
        # --------------------------------

        total_reviews = Review.objects.count()

        # --------------------------------
        # RECENT THERAPISTS
        # --------------------------------

        recent_therapists = Therapist.objects.select_related(
            "user"
        ).order_by("-created_at")[:5]

        therapist_data = []

        for therapist in recent_therapists:

            therapist_data.append(
                {
                    "id": str(therapist.id),

                    "name": (
                        f"{therapist.user.first_name} "
                        f"{therapist.user.last_name}"
                    ),

                    "email": therapist.user.email,

                    "specialization": therapist.specialization,

                    "years_of_experience": (
                        therapist.years_of_experience
                    ),

                    "verification_status": (
                        therapist.verification_status
                    ),

                    "created_at": therapist.created_at,
                }
            )

        # --------------------------------
        # RECENT USERS
        # --------------------------------

        recent_users = User.objects.filter(
            role="USER"
        ).order_by("-created_at")[:5]

        user_data = []

        for user in recent_users:

            user_data.append(
                {
                    "id": str(user.id),

                    "name": (
                        f"{user.first_name} "
                        f"{user.last_name}"
                    ),

                    "email": user.email,

                    "is_verified": user.is_verified,

                    "is_active": user.is_active,

                    "created_at": user.created_at,
                }
            )

        # --------------------------------
        # RESPONSE
        # --------------------------------

        return Response(
            {
                "success": True,

                "data": {
                    "statistics": {

                        "users": {
                            "total": total_users,
                        },

                        "therapists": {
                            "total": total_therapists,
                            "pending": pending_therapists,
                            "approved": approved_therapists,
                            "rejected": rejected_therapists,
                        },

                        "appointments": {
                            "total": total_appointments,
                            "pending": pending_appointments,
                            "completed": completed_appointments,
                            "cancelled": cancelled_appointments,
                        },

                        "messages": {
                            "total": total_messages,
                        },

                        "reviews": {
                            "total": total_reviews,
                        },
                    },

                    "recent_therapists": therapist_data,

                    "recent_users": user_data,
                },
            },
            status=status.HTTP_200_OK,
        )
        



class RefreshTokenView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        # --------------------------------
        # Get refresh token from cookie
        # --------------------------------

        refresh_token = request.COOKIES.get(
            settings.AUTH_REFRESH_COOKIE
        )

        if not refresh_token:
            return Response(
                {
                    "success": False,
                    "message": "Refresh token not found.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:

            # --------------------------------
            # Validate refresh token
            # --------------------------------

            refresh = RefreshToken(
                refresh_token
            )

            # --------------------------------
            # Create new access token
            # --------------------------------

            access_token = refresh.access_token

            # --------------------------------
            # Response
            # --------------------------------

            response = Response(
                {
                    "success": True,
                    "message": "Token refreshed successfully.",
                },
                status=status.HTTP_200_OK,
            )

            # --------------------------------
            # Set new access cookie
            # --------------------------------

            response.set_cookie(
                key=settings.AUTH_COOKIE,
                value=str(access_token),
                max_age=60 * 60,
                httponly=True,
                secure=settings.AUTH_COOKIE_SECURE,
                samesite=settings.AUTH_COOKIE_SAMESITE,
                path=settings.AUTH_COOKIE_PATH,
            )

            return response

        except TokenError:

            return Response(
                {
                    "success": False,
                    "message": "Invalid or expired refresh token.",
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )



class LogoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        response = Response({
            "success": True,
            "message": "Logged out successfully."
        })

        # Delete JWT cookies
        response.delete_cookie(
            key="access",
            path="/",
        )

        response.delete_cookie(
            key="refresh",
            path="/",
        )

        return response






class ForgotPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email")
        otp = request.data.get("otp")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get(
            "confirm_password"
        )

        # --------------------------------
        # Required fields
        # --------------------------------

        if not email:
            return Response(
                {
                    "success": False,
                    "message": "Email is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not otp:
            return Response(
                {
                    "success": False,
                    "message": "OTP is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not new_password:
            return Response(
                {
                    "success": False,
                    "message": "New password is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not confirm_password:
            return Response(
                {
                    "success": False,
                    "message": "Confirm password is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Confirm password
        # --------------------------------

        if new_password != confirm_password:
            return Response(
                {
                    "success": False,
                    "message": "Passwords do not match."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Find user
        # --------------------------------

        try:

            user = User.objects.get(
                email__iexact=email
            )

        except User.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Invalid email or OTP."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Find OTP
        # --------------------------------

        otp_record = (
            OTPVerification.objects
            .filter(
                email__iexact=email,
                otp=otp,
                otp_type="FORGOT_PASSWORD",
                is_used=False,
            )
            .order_by("-created_at")
            .first()
        )

        if not otp_record:

            return Response(
                {
                    "success": False,
                    "message": "Invalid or already used OTP."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # OTP expiration
        # --------------------------------

        if (
            timezone.now()
            > otp_record.created_at
            + timedelta(minutes=5)
        ):

            otp_record.is_used = True

            otp_record.save(
                update_fields=["is_used"]
            )

            return Response(
                {
                    "success": False,
                    "message": "OTP has expired."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Validate password
        # --------------------------------

        try:

            validate_password(
                new_password,
                user
            )

        except ValidationError as e:

            return Response(
                {
                    "success": False,
                    "message": e.messages
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # --------------------------------
        # Change password
        # --------------------------------

        user.set_password(new_password)

        user.save(
            update_fields=["password"]
        )

        # --------------------------------
        # Mark OTP as used
        # --------------------------------

        otp_record.is_used = True

        otp_record.save(
            update_fields=["is_used"]
        )

        return Response(
            {
                "success": True,
                "message": "Password changed successfully."
            },
            status=status.HTTP_200_OK
        )