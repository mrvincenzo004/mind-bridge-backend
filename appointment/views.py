from datetime import datetime, timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from therapist.models import Therapist, TherapistAvailability
from appointment.models import Appointment

class CreateAppointmentView(APIView):

    permission_classes = [IsAuthenticated]
    def post(self, request):

        # =====================================================
        # 1. Get request data
        # =====================================================

        therapist_id = request.data.get("therapist_id")
        appointment_date = request.data.get("appointment_date")
        start_time = request.data.get("start_time")
        session_type = request.data.get("session_type")
        patient_note = request.data.get("patient_note")

        # =====================================================
        # 2. Validate required fields
        # =====================================================

        if not therapist_id:
            return Response(
                {
                    "success": False,
                    "message": "Therapist ID is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not appointment_date:
            return Response(
                {
                    "success": False,
                    "message": "Appointment date is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not start_time:
            return Response(
                {
                    "success": False,
                    "message": "Start time is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not session_type:
            return Response(
                {
                    "success": False,
                    "message": "Session type is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 3. Normalize session type
        # =====================================================

        session_type = session_type.strip().upper()

        if session_type not in ["ONLINE", "OFFLINE"]:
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

        # =====================================================
        # 4. Get therapist
        # =====================================================

        therapist = get_object_or_404(
            Therapist,
            id=therapist_id,
            verification_status="APPROVED",
            is_accepting_patients=True,
        )

        # =====================================================
        # 5. Parse date and time
        # =====================================================

        try:

            appointment_date_obj = datetime.strptime(
                appointment_date,
                "%Y-%m-%d",
            ).date()

            start_time_obj = datetime.strptime(
                start_time,
                "%H:%M",
            ).time()

        except ValueError:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Invalid date or time format. "
                        "Use YYYY-MM-DD and HH:MM."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 6. Appointment cannot be in the past
        # =====================================================

        current_datetime = timezone.localtime()

        appointment_datetime = timezone.make_aware(
            datetime.combine(
                appointment_date_obj,
                start_time_obj,
            ),
            timezone.get_current_timezone(),
        )

        if appointment_datetime <= current_datetime:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment cannot be "
                        "in the past."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 7. Determine day of week
        # =====================================================

        day_name = (
            appointment_date_obj
            .strftime("%A")
            .upper()
        )

        # =====================================================
        # 8. Get therapist availability for selected day
        # =====================================================

        availability = (
            TherapistAvailability.objects
            .filter(
                therapist=therapist,
                day=day_name,
            )
            .first()
        )

        # =====================================================
        # 9. Availability must exist
        # =====================================================

        if not availability:

            return Response(
                {
                    "success": False,
                    "message": (
                        "The therapist has no availability "
                        "configured for this day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 10. Check if therapist is OFF on this day
        # =====================================================

        if not availability.enabled:

            return Response(
                {
                    "success": False,
                    "message": (
                        "The therapist is not available "
                        "on this day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 11. Validate session type for this specific day
        # =====================================================

        if availability.session_type not in [
            "ONLINE",
            "OFFLINE",
            "BOTH",
        ]:

            return Response(
                {
                    "success": False,
                    "message": (
                        "The therapist has an invalid "
                        "session type configured."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if (
            availability.session_type != "BOTH"
            and availability.session_type != session_type
        ):

            available_type = (
                availability.session_type.lower()
            )

            return Response(
                {
                    "success": False,
                    "message": (
                        f"This therapist only offers "
                        f"{available_type} sessions on "
                        f"{day_name.title()}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 12. Validate session duration
        # =====================================================

        session_duration = availability.session_duration

        if not session_duration or session_duration <= 0:

            return Response(
                {
                    "success": False,
                    "message": (
                        "The therapist has an invalid "
                        "session duration configured."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 13. Calculate end time
        # =====================================================

        start_datetime = datetime.combine(
            appointment_date_obj,
            start_time_obj,
        )

        end_datetime = (
            start_datetime
            + timedelta(minutes=session_duration)
        )

        end_time_obj = end_datetime.time()

        # =====================================================
        # 14. Prevent appointment crossing midnight
        # =====================================================

        if end_datetime.date() != appointment_date_obj:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment cannot extend "
                        "into the next day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 15. Validate working hours
        # =====================================================

        if start_time_obj < availability.start_time:

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Appointments on "
                        f"{day_name.title()} start at "
                        f"{availability.start_time.strftime('%I:%M %p')}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if end_time_obj > availability.end_time:

            return Response(
                {
                    "success": False,
                    "message": (
                        f"This appointment exceeds the "
                        f"therapist's working hours. "
                        f"Appointments must finish by "
                        f"{availability.end_time.strftime('%I:%M %p')}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 16. Validate slot alignment
        # =====================================================
        #
        # Example:
        #
        # Start = 10:00
        # Duration = 60 minutes
        #
        # Valid:
        # 10:00
        # 11:00
        # 12:00
        #
        # Invalid:
        # 10:30
        # 11:15
        #
        # =====================================================

        start_minutes = (
            start_time_obj.hour * 60
            + start_time_obj.minute
        )

        availability_start_minutes = (
            availability.start_time.hour * 60
            + availability.start_time.minute
        )

        minutes_from_start = (
            start_minutes
            - availability_start_minutes
        )

        if (
            minutes_from_start < 0
            or minutes_from_start % session_duration != 0
        ):

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Please select a valid "
                        f"{session_duration}-minute "
                        f"appointment slot."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 17. Check maximum patients for the day
        # =====================================================

        max_patients = availability.max_patients

        if max_patients <= 0:

            return Response(
                {
                    "success": False,
                    "message": (
                        "No appointments are available "
                        "for this day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        current_appointments = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=appointment_date_obj,
                status__in=[
                    "PENDING_PAYMENT",
                    "CONFIRMED",
                ],
            )
            .count()
        )

        if current_appointments >= max_patients:

            return Response(
                {
                    "success": False,
                    "message": (
                        "The therapist has reached the "
                        "maximum number of appointments "
                        "for this day."
                    ),
                },
                status=status.HTTP_409_CONFLICT,
            )

        # =====================================================
        # 18. Check conflicting appointment
        # =====================================================

        conflicting_appointment = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=appointment_date_obj,

                start_time__lt=end_time_obj,
                end_time__gt=start_time_obj,

                status__in=[
                    "PENDING_PAYMENT",
                    "CONFIRMED",
                ],
            )
            .exists()
        )

        if conflicting_appointment:

            return Response(
                {
                    "success": False,
                    "message": (
                        "This time slot is already "
                        "booked or temporarily reserved."
                    ),
                },
                status=status.HTTP_409_CONFLICT,
            )

        # =====================================================
        # 19. Consultation fee
        # =====================================================

        consultation_fee = therapist.consultation_fee

        if consultation_fee is None:

            return Response(
                {
                    "success": False,
                    "message": (
                        "This therapist does not have "
                        "a consultation fee configured."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 20. Create appointment
        # =====================================================

        appointment = Appointment.objects.create(

            patient=request.user,

            therapist=therapist,

            appointment_date=appointment_date_obj,

            start_time=start_time_obj,

            end_time=end_time_obj,

            session_type=session_type,

            status="PENDING_PAYMENT",

            consultation_fee=consultation_fee,

            patient_note=patient_note,
        )

        # =====================================================
        # 21. Response
        # =====================================================

        return Response(
            {
                "success": True,

                "message": (
                    "Appointment created. "
                    "Please complete payment."
                ),

                "data": {

                    "appointment_id":
                        str(appointment.id),

                    "therapist_id":
                        str(therapist.id),

                    "appointment_date":
                        appointment.appointment_date,

                    "day":
                        availability.day,

                    "start_time":
                        appointment.start_time,

                    "end_time":
                        appointment.end_time,

                    "session_duration":
                        availability.session_duration,

                    "session_type":
                        appointment.session_type,

                    "day_session_type":
                        availability.session_type,

                    "status":
                        appointment.status,

                    "consultation_fee":
                        appointment.consultation_fee,

                    "max_patients":
                        availability.max_patients,

                    "booked_patients":
                        current_appointments + 1,

                    "remaining_slots":
                        max_patients
                        - (current_appointments + 1),
                },
            },
            status=status.HTTP_201_CREATED,
        )
        
        
        


from datetime import datetime

from django.db.models import Q
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from appointment.models import Appointment
from .serializers import AppointmentSerializer, TherapistAppointmentDetailsSerializer, TherapistAppointmentSerializer



class TherapistAppointmentListView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request):

        # =====================================================
        # 1. Get Therapist
        # =====================================================

        try:
            therapist = request.user.therapist_profile

        except Exception:

            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 2. Base Query
        # =====================================================

        queryset = (
            Appointment.objects
            .select_related(
                "patient",
                "therapist",
                "therapist__user",
            )
            .filter(
                therapist=therapist
            )
            .order_by(
                "-appointment_date",
                "-start_time",
            )
        )

        # =====================================================
        # 3. Status Filter
        # =====================================================

        appointment_status = request.query_params.get(
            "status",
            ""
        ).strip().upper()

        if appointment_status:

            allowed_statuses = [
                "PENDING_PAYMENT",
                "CONFIRMED",
                "COMPLETED",
                "CANCELLED",
                "NO_SHOW",
                "EXPIRED",
            ]

            if appointment_status not in allowed_statuses:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid status."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            queryset = queryset.filter(
                status=appointment_status
            )

        # =====================================================
        # 4. Upcoming
        # =====================================================

        upcoming = request.query_params.get(
            "upcoming",
            ""
        ).strip().lower()

        if upcoming == "true":

            now = timezone.localtime()

            queryset = queryset.filter(
                status="CONFIRMED"
            ).filter(
                Q(
                    appointment_date__gt=now.date()
                )
                |
                Q(
                    appointment_date=now.date(),
                    start_time__gte=now.time()
                )
            ).order_by(
                "appointment_date",
                "start_time",
            )

        # =====================================================
        # 5. Cancelled
        # =====================================================

        cancelled = request.query_params.get(
            "cancelled",
            ""
        ).strip().lower()

        if cancelled == "true":

            queryset = queryset.filter(
                status="CANCELLED"
            )

        # =====================================================
        # 6. Completed
        # =====================================================

        completed = request.query_params.get(
            "completed",
            ""
        ).strip().lower()

        if completed == "true":

            queryset = queryset.filter(
                status="COMPLETED"
            )

        # =====================================================
        # 7. Exact Date
        # =====================================================

        appointment_date = request.query_params.get(
            "date",
            ""
        ).strip()

        if appointment_date:

            try:

                date_value = datetime.strptime(
                    appointment_date,
                    "%Y-%m-%d"
                ).date()

            except ValueError:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid date format. "
                            "Use YYYY-MM-DD."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            queryset = queryset.filter(
                appointment_date=date_value
            )

        # =====================================================
        # 8. Keyword Search
        # =====================================================
        #
        # IMPORTANT:
        #
        # patient is already a User.
        #
        # Correct:
        # patient__first_name
        #
        # NOT:
        # patient__user__first_name
        #
        # =====================================================

        keyword = request.query_params.get(
            "keyword",
            ""
        ).strip()

        if keyword:

            queryset = queryset.filter(

                Q(
                    patient__first_name__icontains=keyword
                )

                |

                Q(
                    patient__last_name__icontains=keyword
                )

                |

                Q(
                    patient__email__icontains=keyword
                )

                |

                Q(
                    patient__phone__icontains=keyword
                )

                |

                Q(
                    patient_note__icontains=keyword
                )

                |

                Q(
                    therapist_note__icontains=keyword
                )

                |

                Q(
                    session_type__icontains=keyword
                )

            )

        # =====================================================
        # 9. Remove duplicates
        # =====================================================

        queryset = queryset.distinct()

        # =====================================================
        # 10. Serialize
        # =====================================================

        serializer = TherapistAppointmentSerializer(
            queryset,
            many=True,
        )

        # =====================================================
        # 11. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "count": queryset.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )
        
        
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import Appointment


class TherapistAppointmentDashboardView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        # =====================================================
        # 1. Get therapist
        # =====================================================

        try:
            therapist = request.user.therapist_profile

        except Exception:

            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 2. Current date and time
        # =====================================================

        now = timezone.localtime()
        today = now.date()
        current_time = now.time()

        # =====================================================
        # 3. Base queryset
        # =====================================================

        appointments = Appointment.objects.filter(
            therapist=therapist
        )

        # =====================================================
        # 4. Today's total
        # =====================================================
        #
        # Includes all appointments scheduled for today.
        #
        # If you only want confirmed appointments, add:
        #
        # status="CONFIRMED"
        #
        # =====================================================

        today_total = appointments.filter(
            appointment_date=today
        ).count()

        # =====================================================
        # 5. Upcoming total
        # =====================================================
        #
        # Future appointments:
        #
        # - Future dates
        # - OR today's appointments whose start time
        #   has not passed
        #
        # Exclude completed/cancelled appointments.
        #
        # =====================================================

        upcoming_total = appointments.filter(
            appointment_date__gt=today,
            status="CONFIRMED",
        ).count()

        upcoming_today = appointments.filter(
            appointment_date=today,
            start_time__gte=current_time,
            status="CONFIRMED",
        ).count()

        upcoming_total += upcoming_today

        # =====================================================
        # 6. Completed total
        # =====================================================

        completed_total = appointments.filter(
            status="COMPLETED"
        ).count()

        # =====================================================
        # 7. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "data": {
                    "today": today_total,
                    "upcoming": upcoming_total,
                    "completed": completed_total,
                },
            },
            status=status.HTTP_200_OK,
        )



class TherapistAppointmentUpdateView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def patch(self, request, appointment_id):

        try:
            therapist = (
                request.user.therapist_profile
            )
        except Therapist.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message":
                        "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            appointment = (
                Appointment.objects
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(
                    id=appointment_id,
                    therapist=therapist,
                )
            )

        except Appointment.DoesNotExist:
            return Response(
                {
                    "success": False,
                    "message":
                        "Appointment not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # ---------------------------------------------
        # Meeting Link
        # ---------------------------------------------

        if "meeting_link" in request.data:

            meeting_link = (
                request.data
                .get("meeting_link")
            )

            if not meeting_link:
                return Response(
                    {
                        "success": False,
                        "message":
                            "Meeting link is required.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            appointment.meeting_link = (
                meeting_link.strip()
            )

        appointment.save()

        serializer = (
            TherapistAppointmentSerializer(
                appointment
            )
        )

        return Response(
            {
                "success": True,
                "message":
                    "Appointment updated successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )



class TherapistAppointmentDetailsView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request, appointment_id):

        # =====================================================
        # 1. Get Therapist
        # =====================================================

        try:

            therapist = request.user.therapist_profile

        except Exception:

            return Response(
                {
                    "success": False,
                    "message": "Therapist profile not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 2. Get Appointment
        # =====================================================

        try:

            appointment = (
                Appointment.objects
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(
                    id=appointment_id,
                    therapist=therapist,
                )
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 3. Serialize
        # =====================================================

        serializer = (
            TherapistAppointmentDetailsSerializer(
                appointment
            )
        )

        # =====================================================
        # 4. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "message": "Appointment details retrieved successfully.",
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


from datetime import datetime, timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from appointment.models import Appointment
from therapist.models import Therapist, TherapistAvailability
from appointment.serializers import TherapistAppointmentSerializer


class TherapistAppointmentRescheduleView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    @transaction.atomic
    def patch(self, request, appointment_id):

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
        # 2. Get Appointment
        # =====================================================

        try:

            appointment = (
                Appointment.objects
                .select_for_update()
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(
                    id=appointment_id,
                    therapist=therapist,
                )
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 3. Appointment Status Validation
        # =====================================================

        blocked_statuses = [
            "COMPLETED",
            "CANCELLED",
            "NO_SHOW",
            "EXPIRED",
        ]

        if appointment.status in blocked_statuses:

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Appointment cannot be rescheduled "
                        f"because its status is "
                        f"{appointment.get_status_display()}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 4. Get Request Data
        # =====================================================

        new_date = request.data.get(
            "appointment_date"
        )

        new_start_time = request.data.get(
            "start_time"
        )

        postponed_reason = request.data.get(
            "appointment_postponed_reason"
        )

        # =====================================================
        # 5. Required Fields
        # =====================================================

        if not new_date:

            return Response(
                {
                    "success": False,
                    "message": "Appointment date is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not new_start_time:

            return Response(
                {
                    "success": False,
                    "message": "Start time is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not postponed_reason:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Postponement reason is required."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        postponed_reason = str(
            postponed_reason
        ).strip()

        if not postponed_reason:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Postponement reason cannot be empty."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 6. Validate Date
        # =====================================================

        try:

            appointment_date = datetime.strptime(
                str(new_date),
                "%Y-%m-%d",
            ).date()

        except (ValueError, TypeError):

            return Response(
                {
                    "success": False,
                    "message": (
                        "Invalid appointment date. "
                        "Use YYYY-MM-DD."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 7. Validate Time
        # =====================================================

        try:

            start_time = datetime.strptime(
                str(new_start_time),
                "%H:%M",
            ).time()

        except (ValueError, TypeError):

            return Response(
                {
                    "success": False,
                    "message": (
                        "Invalid start time. "
                        "Use HH:MM."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 8. Date/Time Cannot Be In The Past
        # =====================================================

        now = timezone.localtime()

        selected_datetime = timezone.make_aware(
            datetime.combine(
                appointment_date,
                start_time,
            ),
            timezone.get_current_timezone(),
        )

        if selected_datetime <= now:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment date and time "
                        "must be in the future."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 9. Get Therapist Availability
        # =====================================================

        day_name = (
            appointment_date
            .strftime("%A")
            .upper()
        )

        try:

            availability = (
                TherapistAvailability.objects
                .get(
                    therapist=therapist,
                    day=day_name,
                )
            )

        except TherapistAvailability.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Therapist has no availability "
                        f"configured for {day_name.title()}."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 10. Availability Enabled
        # =====================================================

        if not availability.enabled:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Therapist is unavailable "
                        "on the selected day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 11. Validate Session Type
        # =====================================================

        if (
            availability.session_type != "BOTH"
            and
            availability.session_type
            != appointment.session_type
        ):

            return Response(
                {
                    "success": False,
                    "message": (
                        f"Therapist does not offer "
                        f"{appointment.get_session_type_display()} "
                        f"sessions on this day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 12. Calculate End Time
        # =====================================================

        duration = (
            appointment.end_time.hour * 60
            + appointment.end_time.minute
        ) - (
            appointment.start_time.hour * 60
            + appointment.start_time.minute
        )

        # Handle unusual midnight crossing
        if duration <= 0:
            duration = (
                availability.session_duration
            )

        start_minutes = (
            start_time.hour * 60
            + start_time.minute
        )

        end_minutes = (
            start_minutes + duration
        )

        if end_minutes >= 24 * 60:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment cannot extend "
                        "into the next day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        end_hour = end_minutes // 60
        end_minute = end_minutes % 60

        from datetime import time

        end_time = time(
            hour=end_hour,
            minute=end_minute,
        )

        # =====================================================
        # 13. Validate Therapist Working Hours
        # =====================================================

        if start_time < availability.start_time:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Selected time is earlier than "
                        "the therapist's available time."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if end_time > availability.end_time:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment extends beyond "
                        "the therapist's available hours."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 14. Validate Session Duration
        # =====================================================

        if duration <= 0:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Invalid appointment duration."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 15. Check Appointment Overlap
        # =====================================================

        overlapping_appointments = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=appointment_date,
            )
            .exclude(
                id=appointment.id
            )
            .exclude(
                status__in=[
                    "CANCELLED",
                    "EXPIRED",
                    "NO_SHOW",
                ]
            )
            .filter(
                start_time__lt=end_time,
                end_time__gt=start_time,
            )
        )

        if overlapping_appointments.exists():

            return Response(
                {
                    "success": False,
                    "message": (
                        "The selected time overlaps "
                        "with another appointment."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 16. Maximum Patients Validation
        # =====================================================

        active_appointments_count = (
            Appointment.objects
            .filter(
                therapist=therapist,
                appointment_date=appointment_date,
            )
            .exclude(
                id=appointment.id
            )
            .exclude(
                status__in=[
                    "CANCELLED",
                    "EXPIRED",
                    "NO_SHOW",
                ]
            )
            .count()
        )

        if (
            active_appointments_count
            >= availability.max_patients
        ):

            return Response(
                {
                    "success": False,
                    "message": (
                        "Therapist has reached the "
                        "maximum number of appointments "
                        "for this day."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 17. Check Same Date & Time
        # =====================================================

        if (
            appointment.appointment_date
            == appointment_date
            and
            appointment.start_time
            == start_time
        ):

            return Response(
                {
                    "success": False,
                    "message": (
                        "The appointment is already "
                        "scheduled for this date and time."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 18. Update Appointment
        # =====================================================

        appointment.appointment_date = (
            appointment_date
        )

        appointment.start_time = (
            start_time
        )

        appointment.end_time = (
            end_time
        )

        appointment.appointment_postponed_reason = (
            postponed_reason
        )

        # Keep appointment confirmed if it was already
        # confirmed. Do not change the payment status.

        appointment.save(
            update_fields=[
                "appointment_date",
                "start_time",
                "end_time",
                "appointment_postponed_reason",
                "updated_at",
            ]
        )

        # =====================================================
        # 19. Serialize Updated Appointment
        # =====================================================

        serializer = (
            TherapistAppointmentSerializer(
                appointment
            )
        )

        # =====================================================
        # 20. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "message": (
                    "Appointment rescheduled successfully."
                ),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )


class TherapistAppointmentCompleteView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def patch(self, request, appointment_id):

        # =====================================================
        # 1. Get Therapist Profile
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
        # 2. Get Appointment
        # =====================================================

        try:

            appointment = (
                Appointment.objects
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(
                    id=appointment_id,
                    therapist=therapist,
                )
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 3. Check Current Status
        # =====================================================

        if appointment.status == "COMPLETED":

            return Response(
                {
                    "success": False,
                    "message": "Appointment is already completed.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 4. Only Confirmed Appointments Can Be Completed
        # =====================================================

        if appointment.status != "CONFIRMED":

            return Response(
                {
                    "success": False,
                    "message": (
                        "Only confirmed appointments "
                        "can be marked as completed."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 5. Check Appointment Date/Time
        # =====================================================

        now = timezone.localtime()

        appointment_datetime = timezone.make_aware(
            timezone.datetime.combine(
                appointment.appointment_date,
                appointment.start_time,
            )
        )

        # Optional:
        # Prevent therapist from completing an appointment
        # before its scheduled start time.

        if appointment_datetime > now:

            return Response(
                {
                    "success": False,
                    "message": (
                        "This appointment has not started yet."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 6. Mark As Completed
        # =====================================================

        appointment.status = "COMPLETED"

        appointment.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        # =====================================================
        # 7. Serialize Updated Appointment
        # =====================================================

        serializer = TherapistAppointmentSerializer(
            appointment
        )

        # =====================================================
        # 8. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "message": (
                    "Appointment marked as completed successfully."
                ),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )



class UserAppointmentListView(APIView):

    permission_classes = [
        IsAuthenticated
    ]

    def get(self, request):

        user = request.user

        # =====================================================
        # 1. Base Query
        # =====================================================

        queryset = (
            Appointment.objects
            .select_related(
                "patient",
                "therapist",
                "therapist__user",
            )
            .filter(
                patient=user
            )
            .order_by(
                "-appointment_date",
                "-start_time",
            )
        )

        # =====================================================
        # 2. Status Filter
        #
        # ?status=CONFIRMED
        # =====================================================

        appointment_status = (
            request.query_params
            .get("status", "")
            .strip()
            .upper()
        )

        if appointment_status:

            allowed_statuses = [
                "PENDING_PAYMENT",
                "CONFIRMED",
                "COMPLETED",
                "CANCELLED",
            ]

            if appointment_status not in allowed_statuses:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid appointment status. "
                            "Use PENDING_PAYMENT, CONFIRMED, "
                            "COMPLETED or CANCELLED."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            queryset = queryset.filter(
                status=appointment_status
            )

        # =====================================================
        # 3. Appointment Type Filter
        #
        # ?appointment_type=ONLINE
        # ?appointment_type=OFFLINE
        # =====================================================

        appointment_type = (
            request.query_params
            .get("appointment_type", "")
            .strip()
            .upper()
        )

        if appointment_type:

            allowed_types = [
                "ONLINE",
                "OFFLINE",
            ]

            if appointment_type not in allowed_types:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid appointment type. "
                            "Use ONLINE or OFFLINE."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            queryset = queryset.filter(
                session_type=appointment_type
            )

        # =====================================================
        # 4. Upcoming Filter
        #
        # ?upcoming=true
        # =====================================================

        upcoming = (
            request.query_params
            .get("upcoming", "")
            .strip()
            .lower()
        )

        if upcoming:

            if upcoming not in ["true", "false"]:

                return Response(
                    {
                        "success": False,
                        "message": (
                            "Invalid upcoming value. "
                            "Use true or false."
                        ),
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if upcoming == "true":

                from django.utils import timezone

                now = timezone.localtime()

                today = now.date()
                current_time = now.time()

                queryset = queryset.filter(
                    Q(
                        appointment_date__gt=today
                    )
                    |
                    Q(
                        appointment_date=today,
                        start_time__gte=current_time
                    )
                )

                queryset = queryset.exclude(
                    status="CANCELLED"
                ).order_by(
                    "appointment_date",
                    "start_time",
                )

        # =====================================================
        # 5. Serialize
        # =====================================================

        serializer = AppointmentSerializer(
            queryset,
            many=True,
        )

        # =====================================================
        # 6. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "count": queryset.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )




class UserAppointmentDetailsView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):

        user = request.user

        # ==========================================
        # CHECK USER ROLE
        # ==========================================

        if user.role != "USER":
            return Response(
                {
                    "success": False,
                    "message": "Only patients can access this endpoint.",
                },
                status=403,
            )

        # ==========================================
        # GET APPOINTMENT
        # ==========================================

        try:

            appointment = (
                Appointment.objects
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(
                    id=appointment_id,
                    patient=user,
                )
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=404,
            )

        # ==========================================
        # SERIALIZE
        # ==========================================

        serializer = AppointmentSerializer(
            appointment,
            context={
                "request": request,
            },
        )

        # ==========================================
        # RESPONSE
        # ==========================================

        return Response(
            {
                "success": True,
                "data": serializer.data,
            },
            status=200,
        )

