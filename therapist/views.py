from django.db import transaction
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from django.utils.dateparse import parse_time

from appointment.models import Appointment
from users.authentication import CustomJWTAuthentication


from .models import Therapist,TherapistAvailability
from .serializer import PatientAppointmentHistorySerializer, TherapistAvailabilitySerializer, TherapistListSerializer, TherapistProfileSerializer

from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from .models import Therapist
from .serializer import TherapistListSerializer



class TherapistSearchView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        # =====================================================
        # Base Queryset
        # Only approved and currently accepting therapists
        # =====================================================

        queryset = (
            Therapist.objects
            .select_related("user")
            .prefetch_related("availabilities")
            .filter(
                verification_status="APPROVED",
                is_accepting_patients=True,
            )
        )

        # =====================================================
        # 1. Keyword Search
        # =====================================================

        keyword = request.query_params.get(
            "keyword",
            ""
        ).strip()

        if keyword:

            queryset = queryset.filter(
                Q(user__first_name__icontains=keyword)
                | Q(user__last_name__icontains=keyword)
                | Q(biography__icontains=keyword)
                | Q(hospital__icontains=keyword)
                | Q(clinic_address__icontains=keyword)
            )

        # =====================================================
        # 2. Specialization
        # =====================================================

        specialization = request.query_params.get(
            "specialization",
            ""
        ).strip()

        if (
            specialization
            and specialization.lower() != "all"
        ):

            queryset = queryset.filter(
                specialization__icontains=specialization
            )

        # =====================================================
        # 3. Session Type
        # =====================================================
        #
        # Session type is stored PER DAY in
        # TherapistAvailability.
        #
        # ONLINE:
        #   Therapist must have at least one enabled
        #   ONLINE availability.
        #
        # OFFLINE:
        #   Therapist must have at least one enabled
        #   OFFLINE availability.
        #
        # Disabled days are ignored.
        #
        # =====================================================

        session_type = request.query_params.get(
            "session_type",
            ""
        ).strip().upper()

        if session_type and session_type != "ALL":

            if session_type not in [
                "ONLINE",
                "OFFLINE",
            ]:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid session type. "
                            "Use ONLINE or OFFLINE."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            queryset = queryset.filter(
                availabilities__enabled=True,
                availabilities__session_type=session_type,
            )

        # =====================================================
        # 4. City
        # =====================================================

        city = request.query_params.get(
            "city",
            ""
        ).strip()

        if city:

            queryset = queryset.filter(
                Q(user__city__icontains=city)
                | Q(clinic_address__icontains=city)
                | Q(hospital__icontains=city)
            )

        # =====================================================
        # 5. Experience
        # =====================================================

        experience = request.query_params.get(
            "experience",
            ""
        ).strip()

        if (
            experience
            and experience.lower() != "any"
        ):

            if experience == "0-2":

                queryset = queryset.filter(
                    years_of_experience__gte=0,
                    years_of_experience__lte=2,
                )

            elif experience == "3-5":

                queryset = queryset.filter(
                    years_of_experience__gte=3,
                    years_of_experience__lte=5,
                )

            elif experience == "5-10":

                queryset = queryset.filter(
                    years_of_experience__gte=5,
                    years_of_experience__lte=10,
                )

            elif experience == "10+":

                queryset = queryset.filter(
                    years_of_experience__gte=10
                )

        # =====================================================
        # 6. Language
        # =====================================================

        language = request.query_params.get(
            "language",
            ""
        ).strip()

        if (
            language
            and language.lower() != "all"
        ):

            queryset = queryset.filter(
                languages__icontains=language
            )

        # =====================================================
        # 7. Gender Preference
        # =====================================================

        gender = request.query_params.get(
            "gender",
            ""
        ).strip()

        if (
            gender
            and gender.lower()
            not in [
                "all",
                "no preference",
            ]
        ):

            queryset = queryset.filter(
                user__gender__iexact=gender
            )

        # =====================================================
        # 8. Consultation Fee
        # =====================================================

        min_price = request.query_params.get(
            "min_price"
        )

        max_price = request.query_params.get(
            "max_price"
        )

        if min_price:

            try:

                queryset = queryset.filter(
                    consultation_fee__gte=float(
                        min_price
                    )
                )

            except ValueError:

                return Response(
                    {
                        "success": False,
                        "message": "Invalid minimum price.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        if max_price:

            try:

                queryset = queryset.filter(
                    consultation_fee__lte=float(
                        max_price
                    )
                )

            except ValueError:

                return Response(
                    {
                        "success": False,
                        "message": "Invalid maximum price.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # =====================================================
        # Remove duplicate therapists
        # =====================================================

        queryset = queryset.distinct()

        # =====================================================
        # Serialize
        # =====================================================

        serializer = TherapistListSerializer(
            queryset,
            many=True,
        )

        # =====================================================
        # Response
        # =====================================================

        return Response(
            {
                "success": True,
                "count": queryset.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class PendingTherapistsView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    authentication_classes = [
        CustomJWTAuthentication
    ]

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
        # Get Pending Therapists
        # --------------------------------

        therapists = (
            Therapist.objects
            .select_related("user")
            .filter(
                verification_status="PENDING"
            )
            .order_by("-created_at")
        )

        # --------------------------------
        # Serialize Data
        # --------------------------------

        therapist_data = []

        for therapist in therapists:

            therapist_data.append(
                {
                    "id": str(therapist.id),

                    "user": {
                        "id": str(
                            therapist.user.id
                        ),

                        "email": (
                            therapist.user.email
                        ),

                        "first_name": (
                            therapist.user.first_name
                        ),

                        "last_name": (
                            therapist.user.last_name
                        ),

                        "phone": (
                            therapist.user.phone
                        ),

                        "gender": (
                            therapist.user.gender
                        ),

                        "date_of_birth": (
                            therapist.user.date_of_birth
                        ),

                        "country": (
                            therapist.user.country
                        ),

                        "city": (
                            therapist.user.city
                        ),

                        "profile_image": (
                            therapist.user.profile_image.url
                            if therapist.user.profile_image
                            else None
                        ),
                    },

                    "license_number": (
                        therapist.license_number
                    ),

                    "specialization": (
                        therapist.specialization
                    ),

                    "qualifications": (
                        therapist.qualifications
                    ),

                    "languages": (
                        therapist.languages
                    ),

                    "years_of_experience": (
                        therapist.years_of_experience
                    ),

                    "biography": (
                        therapist.biography
                    ),

                    "consultation_fee": str(
                        therapist.consultation_fee
                    ),
                    "hospital": (
                        therapist.hospital
                    ),

                    "clinic_address": (
                        therapist.clinic_address
                    ),
                    

                    "certificate": (
                        therapist.certificate.url
                        if therapist.certificate
                        else None
                    ),

                    "resume": (
                        therapist.resume.url
                        if therapist.resume
                        else None
                    ),

                    "verification_status": (
                        therapist.verification_status
                    ),

                    "created_at": (
                        therapist.created_at
                    ),
                }
            )

        # --------------------------------
        # Response
        # --------------------------------

        return Response(
            {
                "success": True,

                "count": len(
                    therapist_data
                ),

                "data": therapist_data,
            },

            status=status.HTTP_200_OK,
        )



class ApproveTherapistView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    authentication_classes = [
        CustomJWTAuthentication
    ]

    def post(self, request, therapist_id):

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
        # Get Therapist
        # --------------------------------

        try:

            therapist = Therapist.objects.select_related(
                "user"
            ).get(
                id=therapist_id
            )

        except Therapist.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # --------------------------------
        # Check Status
        # --------------------------------

        if therapist.verification_status != "PENDING":

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Therapist is already "
                        f"{therapist.verification_status.lower()}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # --------------------------------
        # Approve
        # --------------------------------

        therapist.verification_status = "APPROVED"

        therapist.user.is_verified = True

        therapist.user.save(
            update_fields=["is_verified"]
        )

        therapist.save(
            update_fields=[
                "verification_status",
                "updated_at",
            ]
        )

        return Response(
            {
                "success": True,
                "message": "Therapist approved successfully.",
                "data": {
                    "id": str(therapist.id),
                    "verification_status": (
                        therapist.verification_status
                    ),
                },
            },
            status=status.HTTP_200_OK,
        )
        

class RejectTherapistView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    authentication_classes = [
        CustomJWTAuthentication
    ]

    def post(self, request, therapist_id):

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
        # Get Therapist
        # --------------------------------

        try:

            therapist = Therapist.objects.select_related(
                "user"
            ).get(
                id=therapist_id
            )

        except Therapist.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # --------------------------------
        # Check Status
        # --------------------------------

        if therapist.verification_status != "PENDING":

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Therapist is already "
                        f"{therapist.verification_status.lower()}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # --------------------------------
        # Reject
        # --------------------------------

        therapist.verification_status = "REJECTED"

        therapist.user.is_verified = False

        therapist.user.save(
            update_fields=["is_verified"]
        )

        therapist.save(
            update_fields=[
                "verification_status",
                "updated_at",
            ]
        )

        return Response(
            {
                "success": True,
                "message": "Therapist rejected successfully.",
                "data": {
                    "id": str(therapist.id),
                    "verification_status": (
                        therapist.verification_status
                    ),
                },
            },
            status=status.HTTP_200_OK,
        )
        
        
class TherapistProfileView(APIView):

    permission_classes = [AllowAny]

    def get(self, request, therapist_id):

        try:
            therapist = (
                Therapist.objects
                .select_related("user")
                .get(
                    id=therapist_id,
                    verification_status="APPROVED",
                )
            )

        except Therapist.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        therapist_serializer = (
            TherapistProfileSerializer(
                therapist
            )
        )

        # ------------------------------------
        # Patient appointment history
        # ------------------------------------

        appointment_history = []

        # Only retrieve history when
        # authenticated as a patient.
        if (
            request.user.is_authenticated
            and request.user.role == "USER"
        ):

            appointments = (
                Appointment.objects
                .filter(
                    patient=request.user,
                    therapist=therapist,
                )
                .order_by("-appointment_date", "-start_time")
            )

            appointment_history = (
                PatientAppointmentHistorySerializer(
                    appointments,
                    many=True,
                ).data
            )

        return Response(
            {
                "success": True,

                "data": {
                    "therapist":
                        therapist_serializer.data,

                    "appointment_history":
                        appointment_history,
                },
            },
            status=status.HTTP_200_OK,
        )




class TherapistAvailabilityView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request):

        # =====================================================
        # 1. Get Logged-in Therapist
        # =====================================================

        try:

            therapist = request.user.therapist_profile

        except Therapist.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 2. Get All Availability
        # =====================================================

        availabilities = (
            TherapistAvailability.objects
            .filter(
                therapist=therapist
            )
            .order_by(
                "id"
            )
        )

        # =====================================================
        # 3. Serialize
        # =====================================================

        serializer = TherapistAvailabilitySerializer(
            availabilities,
            many=True,
        )

        # =====================================================
        # 4. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "count": availabilities.count(),
                "data": {
                    "availabilities": serializer.data
                },
            },
            status=status.HTTP_200_OK,
        )




class TherapistAvailabilityUpdateView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def put(self, request):

        # =====================================================
        # 1. Get Therapist
        # =====================================================

        try:
            therapist = request.user.therapist_profile

        except Therapist.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 2. Get Availability Data
        # =====================================================

        availabilities = request.data.get(
            "availabilities"
        )

        if not isinstance(availabilities, list):

            return Response(
                {
                    "success": False,
                    "message": "availabilities must be an array.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not availabilities:

            return Response(
                {
                    "success": False,
                    "message": "Availability data is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 3. Allowed Values
        # =====================================================

        allowed_days = {
            "MONDAY",
            "TUESDAY",
            "WEDNESDAY",
            "THURSDAY",
            "FRIDAY",
            "SATURDAY",
            "SUNDAY",
        }

        allowed_session_types = {
            "ONLINE",
            "OFFLINE",
            "BOTH",
        }

        allowed_durations = {
            30,
            45,
            60,
            90,
        }

        # =====================================================
        # 4. Prevent Duplicate Days
        # =====================================================

        received_days = set()

        # =====================================================
        # 5. Validate All Records
        # =====================================================

        for item in availabilities:

            if not isinstance(item, dict):

                return Response(
                    {
                        "success": False,
                        "message":
                            "Each availability must be an object.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            day = str(
                item.get("day", "")
            ).strip().upper()

            if not day:

                return Response(
                    {
                        "success": False,
                        "message": "Day is required.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if day not in allowed_days:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"Invalid day: {day}.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if day in received_days:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"Duplicate availability for {day}.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            received_days.add(day)

            # ---------------------------------------------
            # Enabled
            # ---------------------------------------------

            enabled = item.get(
                "enabled",
                True
            )

            if not isinstance(enabled, bool):

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: enabled must be true or false.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # ---------------------------------------------
            # Session Type
            # ---------------------------------------------

            session_type = str(
                item.get(
                    "session_type",
                    "BOTH"
                )
            ).strip().upper()

            if session_type not in allowed_session_types:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Invalid session type.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # ---------------------------------------------
            # Start / End Time
            # ---------------------------------------------

            start_time_string = str(
                item.get(
                    "start_time",
                    ""
                )
            ).strip()

            end_time_string = str(
                item.get(
                    "end_time",
                    ""
                )
            ).strip()

            if not start_time_string:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Start time is required.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if not end_time_string:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: End time is required.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            start_time = parse_time(
                start_time_string
            )

            end_time = parse_time(
                end_time_string
            )

            if start_time is None:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Invalid start time.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if end_time is None:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Invalid end time.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Only validate working hours
            # when the day is enabled.

            if enabled and start_time >= end_time:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: End time must be after start time.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # ---------------------------------------------
            # Session Duration
            # ---------------------------------------------

            session_duration = item.get(
                "session_duration"
            )

            try:

                session_duration = int(
                    session_duration
                )

            except (
                TypeError,
                ValueError
            ):

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Invalid session duration.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if session_duration not in allowed_durations:

                return Response(
                    {
                        "success": False,
                        "message":
                            (
                                f"{day}: Invalid session duration. "
                                "Use 30, 45, 60 or 90 minutes."
                            ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # ---------------------------------------------
            # Maximum Patients
            # ---------------------------------------------

            max_patients = item.get(
                "max_patients"
            )

            try:

                max_patients = int(
                    max_patients
                )

            except (
                TypeError,
                ValueError
            ):

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Invalid maximum patients value.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if max_patients < 0:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Maximum patients cannot be negative.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Enabled day should have at least
            # one patient capacity.

            if enabled and max_patients == 0:

                return Response(
                    {
                        "success": False,
                        "message":
                            f"{day}: Maximum patients must be greater than 0.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # =====================================================
        # 6. Optional: Require All 7 Days
        # =====================================================

        missing_days = (
            allowed_days - received_days
        )

        if missing_days:

            return Response(
                {
                    "success": False,
                    "message":
                        "Availability must contain all seven days.",
                    "missing_days":
                        sorted(missing_days),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 7. Save
        # =====================================================

        try:

            with transaction.atomic():

                for item in availabilities:

                    day = str(
                        item["day"]
                    ).strip().upper()

                    TherapistAvailability.objects.update_or_create(

                        therapist=therapist,

                        day=day,

                        defaults={
                            "enabled":
                                item.get(
                                    "enabled",
                                    True
                                ),

                            "start_time":
                                parse_time(
                                    str(
                                        item["start_time"]
                                    )
                                ),

                            "end_time":
                                parse_time(
                                    str(
                                        item["end_time"]
                                    )
                                ),

                            "session_type":
                                str(
                                    item.get(
                                        "session_type",
                                        "BOTH"
                                    )
                                ).strip().upper(),

                            "session_duration":
                                int(
                                    item[
                                        "session_duration"
                                    ]
                                ),

                            "max_patients":
                                int(
                                    item[
                                        "max_patients"
                                    ]
                                ),
                        }
                    )

            # =================================================
            # 8. Get Updated Data
            # =================================================

            updated_availabilities = (
                TherapistAvailability.objects
                .filter(
                    therapist=therapist
                )
                .order_by("day")
            )

            serializer = (
                TherapistAvailabilitySerializer(
                    updated_availabilities,
                    many=True
                )
            )

            # =================================================
            # 9. Response
            # =================================================

            return Response(
                {
                    "success": True,
                    "message":
                        "Availability updated successfully.",
                    "data": {
                        "availabilities":
                            serializer.data
                    }
                },
                status=status.HTTP_200_OK,
            )

        except Exception as e:

            return Response(
                {
                    "success": False,
                    "message":
                        "Unable to update availability.",
                    "error": str(e),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )




from datetime import date, timedelta

from django.db.models import Count, Avg, Sum
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from therapist.models import Therapist
from appointment.models import Appointment
from messaging.models import Message
from review.models import Review


class TherapistDashboardView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # =====================================================
        # CHECK ROLE
        # =====================================================

        if user.role != "THERAPIST":
            return Response(
                {
                    "success": False,
                    "message": "Only therapists can access this dashboard."
                },
                status=403
            )

        # =====================================================
        # GET THERAPIST
        # =====================================================

        therapist = (
            Therapist.objects
            .filter(user=user)
            .first()
        )

        if not therapist:
            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found."
                },
                status=404
            )

        # =====================================================
        # DATES
        # =====================================================

        today = timezone.localdate()

        start_of_week = (
            today - timedelta(days=today.weekday())
        )

        start_of_month = today.replace(day=1)

        # =====================================================
        # TODAY'S APPOINTMENTS
        # =====================================================

        today_appointments = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=today,
                status__in=[
                    "CONFIRMED",
                    "COMPLETED",
                ]
            )
            .select_related(
                "patient"
            )
            .order_by(
                "start_time"
            )
        )

        # =====================================================
        # TODAY'S SESSION COUNT
        # =====================================================

        today_sessions = today_appointments.count()

        # =====================================================
        # TOTAL PATIENTS
        # =====================================================

        patients_count = (
            Appointment.objects
            .filter(
                therapist=therapist,
                status__in=[
                    "CONFIRMED",
                    "COMPLETED",
                ]
            )
            .values(
                "patient_id"
            )
            .distinct()
            .count()
        )

        # =====================================================
        # RATING
        # =====================================================

        rating_data = (
            Review.objects
            .filter(
                therapist=therapist
            )
            .aggregate(
                average_rating=Avg("rating")
            )
        )

        average_rating = (
            round(
                rating_data["average_rating"],
                1
            )
            if rating_data["average_rating"]
            else 0
        )

        # =====================================================
        # MONTHLY EARNINGS
        # =====================================================

        monthly_earnings = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date__gte=start_of_month,
                appointment_date__lte=today,
                status="COMPLETED",
            )
            .aggregate(
                total=Sum("consultation_fee")
            )
        )

        monthly_total = (
            monthly_earnings["total"]
            or 0
        )

        # =====================================================
        # TODAY EARNINGS
        # =====================================================

        today_earnings = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=today,
                status="COMPLETED",
            )
            .aggregate(
                total=Sum("consultation_fee")
            )
        )

        today_total = (
            today_earnings["total"]
            or 0
        )

        # =====================================================
        # WEEK EARNINGS
        # =====================================================

        week_earnings = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date__gte=start_of_week,
                appointment_date__lte=today,
                status="COMPLETED",
            )
            .aggregate(
                total=Sum("consultation_fee")
            )
        )

        week_total = (
            week_earnings["total"]
            or 0
        )

        # =====================================================
        # TODAY'S SESSIONS
        # =====================================================

        sessions = []

        for appointment in today_appointments:

            patient = appointment.patient

            sessions.append(
                {
                    "id": str(appointment.id),

                    "patient_id": str(
                        patient.id
                    ),

                    "patient_name": (
                        f"{patient.first_name} "
                        f"{patient.last_name}"
                    ),

                    "patient_image": (
                        request.build_absolute_uri(
                            patient.profile_image.url
                        )
                        if getattr(
                            patient,
                            "profile_image",
                            None
                        )
                        else None
                    ),

                    "session_type":
                        appointment.session_type,

                    "appointment_date":
                        appointment.appointment_date,

                    "start_time":
                        appointment.start_time,

                    "end_time":
                        appointment.end_time,

                    "meeting_link":
                        appointment.meeting_link,

                    "status":
                        appointment.status,
                }
            )

        # =====================================================
        # RECENT MESSAGES
        # =====================================================

        messages = (
            Message.objects
            .filter(
                receiver=user
            )
            .select_related(
                "sender"
            )
            .order_by(
                "-created_at"
            )[:5]
        )

        recent_messages = []

        for message in messages:

            sender = message.sender

            recent_messages.append(
                {
                    "id": str(message.id),

                    "sender_id": str(
                        sender.id
                    ),

                    "sender_name": (
                        f"{sender.first_name} "
                        f"{sender.last_name}"
                    ),

                    "sender_image": (
                        request.build_absolute_uri(
                            sender.profile_image.url
                        )
                        if getattr(
                            sender,
                            "profile_image",
                            None
                        )
                        else None
                    ),

                    "content":
                        message.content,

                    "created_at":
                        message.created_at,
                }
            )

        # =====================================================
        # RESPONSE
        # =====================================================

        return Response(
            {
                "success": True,

                "data": {

                    # -----------------------------------------
                    # Therapist
                    # -----------------------------------------

                    "therapist": {
                        "id": str(
                            therapist.id
                        ),

                        "first_name":
                            user.first_name,

                        "last_name":
                            user.last_name,

                        "profile_image": (
                            request.build_absolute_uri(
                                user.profile_image.url
                            )
                            if getattr(
                                user,
                                "profile_image",
                                None
                            )
                            else None
                        ),
                    },

                    # -----------------------------------------
                    # Stats
                    # -----------------------------------------

                    "stats": {
                        "today_sessions":
                            today_sessions,

                        "patients":
                            patients_count,

                        "rating":
                            average_rating,

                        "monthly_earnings":
                            monthly_total,
                    },

                    # -----------------------------------------
                    # Today's sessions
                    # -----------------------------------------

                    "today_sessions":
                        sessions,

                    # -----------------------------------------
                    # Recent messages
                    # -----------------------------------------

                    "recent_messages":
                        recent_messages,

                    # -----------------------------------------
                    # Earnings
                    # -----------------------------------------

                    "earnings": {
                        "today":
                            today_total,

                        "this_week":
                            week_total,

                        "this_month":
                            monthly_total,
                    },
                }
            }
        )


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from therapist.models import Therapist
from review.models import Review


class TherapistFinalProfileView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        user = request.user

        # ==========================================
        # Check therapist
        # ==========================================

        if user.role != "THERAPIST":
            return Response(
                {
                    "success": False,
                    "message": "Only therapists can access this profile."
                },
                status=403
            )

        # ==========================================
        # Get therapist
        # ==========================================

        therapist = (
            Therapist.objects
            .select_related("user")
            .filter(user=user)
            .first()
        )

        if not therapist:
            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found."
                },
                status=404
            )

        # ==========================================
        # Get reviews
        # ==========================================

        reviews = (
            Review.objects
            .filter(therapist=therapist)
            .select_related("patient")
            .order_by("-created_at")
        )

        review_data = []

        for review in reviews:

            patient = review.patient

            review_data.append({
                "id": str(review.id),

                "patient": {
                    "id": str(patient.id),

                    "first_name":
                        patient.first_name,

                    "last_name":
                        patient.last_name,

                    "profile_image": (
                        request.build_absolute_uri(
                            patient.profile_image.url
                        )
                        if patient.profile_image
                        else None
                    ),
                },

                "rating":
                    review.rating,

                "comment":
                    review.comment,

                "created_at":
                    review.created_at,

                "updated_at":
                    review.updated_at,
            })

        # ==========================================
        # Profile Image
        # ==========================================

        profile_image = None

        if user.profile_image:

            profile_image = (
                request.build_absolute_uri(
                    user.profile_image.url
                )
            )

        # ==========================================
        # Response
        # ==========================================

        data = {

            # --------------------------------------
            # Basic Information
            # --------------------------------------

            "id":
                str(therapist.id),

            "first_name":
                user.first_name,

            "last_name":
                user.last_name,

            "email":
                user.email,

            "phone":
                user.phone,

            "profile_image":
                profile_image,

            # --------------------------------------
            # Professional Information
            # --------------------------------------

            "license_number":
                therapist.license_number,

            "specialization":
                therapist.specialization,

            "qualifications":
                therapist.qualifications,

            "languages":
                therapist.languages,

            "years_of_experience":
                therapist.years_of_experience,

            "biography":
                therapist.biography,

            "consultation_fee":
                therapist.consultation_fee,

            # --------------------------------------
            # Hospital / Clinic
            # --------------------------------------

            "hospital":
                therapist.hospital,

            "clinic_address":
                therapist.clinic_address,

            # --------------------------------------
            # Verification
            # --------------------------------------

            "verification_status":
                therapist.verification_status,

            # --------------------------------------
            # Statistics
            # --------------------------------------

            "rating":
                therapist.rating,

            "total_reviews":
                therapist.total_reviews,

            "total_sessions":
                therapist.total_sessions,

            # --------------------------------------
            # Patient Settings
            # --------------------------------------

            "is_accepting_patients":
                therapist.is_accepting_patients,

            # --------------------------------------
            # Reviews
            # --------------------------------------

            "reviews":
                review_data,
        }

        return Response(
            {
                "success": True,
                "data": data,
            },
            status=200
        )