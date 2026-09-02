from rest_framework import serializers
from appointment.models import Appointment

class TherapistAppointmentSerializer(
    serializers.ModelSerializer
):

    patient_name = serializers.SerializerMethodField()
    patient_email = serializers.EmailField(
        source="patient.email",
        read_only=True,
    )
    patient_phone = serializers.CharField(
        source="patient.phone",
        read_only=True,
    )
    patient_profile_image = serializers.ImageField(
        source="patient.profile_image",
        read_only=True,
        allow_null=True,
    )

    duration = serializers.SerializerMethodField()

    class Meta:
        model = Appointment

        fields = [
            "id",

            # Patient
            "patient",
            "patient_name",
            "patient_email",
            "patient_phone",
            "patient_profile_image",

            # Appointment
            "appointment_date",
            "start_time",
            "end_time",
            "duration",
            "session_type",
            "status",

            # Payment
            "consultation_fee",

            # Meeting
            "meeting_link",
            "meeting_location",

            # Notes
            "patient_note",
            "therapist_note",

            # Changes
            "appointment_postponed_reason",
            "cancellation_reason",

            # Timestamps
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]

    def get_patient_name(self, obj):

        return (
            f"{obj.patient.first_name} "
            f"{obj.patient.last_name}"
        ).strip()

    def get_duration(self, obj):

        if not obj.start_time or not obj.end_time:
            return None

        start = obj.start_time.hour * 60 + obj.start_time.minute

        end = obj.end_time.hour * 60 + obj.end_time.minute

        duration = end - start

        if duration <= 0:
            return None

        return duration



class TherapistAppointmentDetailsSerializer(
    serializers.ModelSerializer
):

    patient = serializers.SerializerMethodField()
    therapist = serializers.SerializerMethodField()

    class Meta:
        model = Appointment

        fields = [
            "id",

            # Patient
            "patient",

            # Therapist
            "therapist",

            # Appointment
            "appointment_date",
            "start_time",
            "end_time",
            "session_type",
            "status",

            # Payment
            "consultation_fee",

            # Meeting
            "meeting_link",
            "meeting_location",

            # Notes
            "patient_note",
            "therapist_note",

            # Appointment changes
            "appointment_postponed_reason",
            "cancellation_reason",

            # Timestamps
            "created_at",
            "updated_at",
        ]

    def get_patient(self, obj):

        user = obj.patient

        return {
            "id": str(user.id),
            "first_name": user.first_name,
            "last_name": user.last_name,
            "email": user.email,
            "phone": user.phone,
            "profile_image": (
                user.profile_image.url
                if user.profile_image
                else None
            ),
        }

    def get_therapist(self, obj):

        therapist = obj.therapist
        user = therapist.user

        return {
            "id": str(therapist.id),
            "first_name": user.first_name,
            "last_name": user.last_name,
        }

from rest_framework import serializers

from .models import Appointment


class AppointmentSerializer(serializers.ModelSerializer):

    therapist_name = serializers.SerializerMethodField()
    therapist_image = serializers.SerializerMethodField()
    specialization = serializers.SerializerMethodField()
    duration = serializers.SerializerMethodField()

    class Meta:
        model = Appointment

        fields = [
            "id",

            # Patient
            "patient",

            # Therapist
            "therapist",
            "therapist_name",
            "therapist_image",
            "specialization",

            # Appointment
            "appointment_date",
            "start_time",
            "end_time",
            "session_type",
            "consultation_fee",
            "status",

            # Notes / meeting
            "patient_note",
            "meeting_link",
            "appointment_postponed_reason",

            # Calculated
            "duration",

            # Timestamps
            "created_at",
            "updated_at",
        ]

    def get_therapist_name(self, obj):

        if not obj.therapist:
            return None

        user = obj.therapist.user

        return f"{user.first_name} {user.last_name}".strip()

    def get_therapist_image(self, obj):

        if not obj.therapist:
            return None

        user = obj.therapist.user

        if not user.profile_image:
            return None

        request = self.context.get("request")

        if request:
            return request.build_absolute_uri(
                user.profile_image.url
            )

        return user.profile_image.url

    def get_specialization(self, obj):

        if not obj.therapist:
            return []

        return obj.therapist.specialization

    def get_duration(self, obj):

        if not obj.start_time or not obj.end_time:
            return 0

        start = obj.start_time
        end = obj.end_time

        start_minutes = (
            start.hour * 60 +
            start.minute
        )

        end_minutes = (
            end.hour * 60 +
            end.minute
        )

        # Handles normal same-day appointments
        duration = end_minutes - start_minutes

        # Safety for crossing midnight
        if duration < 0:
            duration += 24 * 60

        return duration