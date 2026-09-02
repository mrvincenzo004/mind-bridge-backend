from rest_framework import serializers

from appointment.models import Appointment
from .models import Therapist, TherapistAvailability


# ==========================================================
# Therapist Availability Serializer
# ==========================================================

class TherapistAvailabilitySerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = TherapistAvailability

        fields = [
            "id",
            "day",
            "enabled",
            "start_time",
            "end_time",
            "session_type",
            "session_duration",
            "max_patients",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


# ==========================================================
# Therapist Serializer
# Used for creating/updating therapist profile
# ==========================================================

class TherapistSerializer(
    serializers.ModelSerializer
):

    # Ensure JSON array fields validate properly
    specialization = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )

    qualifications = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )

    languages = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list,
    )

    class Meta:
        model = Therapist

        fields = [
            "id",

            # Professional information
            "license_number",
            "specialization",
            "qualifications",
            "languages",
            "years_of_experience",
            "biography",
            "consultation_fee",

            # Clinic
            "hospital",
            "clinic_address",

            # Documents
            "certificate",
            "resume",

            # Verification
            "verification_status",

            # Statistics
            "rating",
            "total_reviews",
            "total_sessions",

            # Patient settings
            "is_accepting_patients",

            # Timestamps
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "verification_status",
            "rating",
            "total_reviews",
            "total_sessions",
            "created_at",
            "updated_at",
        ]


# ==========================================================
# Therapist List Serializer
# ==========================================================

class TherapistListSerializer(
    serializers.ModelSerializer
):

    # ------------------------------------------------------
    # User information
    # ------------------------------------------------------

    first_name = serializers.CharField(
        source="user.first_name"
    )

    last_name = serializers.CharField(
        source="user.last_name"
    )

    email = serializers.EmailField(
        source="user.email"
    )

    gender = serializers.CharField(
        source="user.gender"
    )

    country = serializers.CharField(
        source="user.country"
    )

    city = serializers.CharField(
        source="user.city"
    )

    profile_image = serializers.ImageField(
        source="user.profile_image",
        allow_null=True
    )

    # ------------------------------------------------------
    # Overall session type
    #
    # Calculated from enabled weekly availability.
    #
    # ONLINE  -> only online days
    # OFFLINE -> only offline days
    # BOTH    -> online + offline days
    # ------------------------------------------------------

    session_type = serializers.SerializerMethodField()

    # ------------------------------------------------------
    # Weekly availability
    #
    # Only enabled days are returned.
    # ------------------------------------------------------

    availability = serializers.SerializerMethodField()

    # ------------------------------------------------------
    # Calculate overall session type
    # ------------------------------------------------------

    def get_session_type(self, obj):

        session_types = set(
            obj.availabilities
            .filter(enabled=True)
            .values_list(
                "session_type",
                flat=True
            )
        )

        has_online = "ONLINE" in session_types
        has_offline = "OFFLINE" in session_types

        if has_online and has_offline:
            return "BOTH"

        if has_online:
            return "ONLINE"

        if has_offline:
            return "OFFLINE"

        return None

    # ------------------------------------------------------
    # Return weekly availability
    # ------------------------------------------------------

    def get_availability(self, obj):

        availabilities = (
            obj.availabilities
            .filter(enabled=True)
            .order_by("day")
        )

        return TherapistAvailabilitySerializer(
            availabilities,
            many=True
        ).data

    # ------------------------------------------------------
    # Meta
    # ------------------------------------------------------

    class Meta:

        model = Therapist

        fields = [
            "id",

            # User information
            "first_name",
            "last_name",
            "email",
            "gender",
            "country",
            "city",
            "profile_image",

            # Therapist information
            "license_number",
            "specialization",
            "qualifications",
            "languages",
            "years_of_experience",
            "biography",
            "consultation_fee",

            # Clinic
            "hospital",
            "clinic_address",

            # Session information
            "session_type",
            "availability",

            # Statistics
            "rating",
            "total_reviews",
            "total_sessions",

            # Status
            "verification_status",
            "is_accepting_patients",

            # Created
            "created_at",
        ]

# ==========================================================
# Therapist Profile Serializer
# ==========================================================

class TherapistProfileSerializer(
    serializers.ModelSerializer
):

    first_name = serializers.CharField(
        source="user.first_name"
    )

    last_name = serializers.CharField(
        source="user.last_name"
    )

    profile_image = serializers.ImageField(
        source="user.profile_image",
        allow_null=True
    )

    gender = serializers.CharField(
        source="user.gender",
        allow_null=True
    )

    country = serializers.CharField(
        source="user.country",
        allow_null=True
    )

    city = serializers.CharField(
        source="user.city",
        allow_null=True
    )

    # ---------------------------------------------
    # Weekly Availability
    # ---------------------------------------------

    availability = TherapistAvailabilitySerializer(
        source="availabilities",
        many=True,
        read_only=True,
    )

    class Meta:
        model = Therapist

        fields = [
            "id",

            # Public user information
            "first_name",
            "last_name",
            "profile_image",
            "gender",
            "country",
            "city",

            # Professional information
            "specialization",
            "qualifications",
            "languages",
            "years_of_experience",
            "biography",

            # Consultation
            "consultation_fee",
            "hospital",
            "clinic_address",

            # Statistics
            "rating",
            "total_reviews",
            "total_sessions",

            # Availability
            "availability",

            # Status
            "is_accepting_patients",
        ]


# ==========================================================
# Patient Appointment History Serializer
# ==========================================================

class PatientAppointmentHistorySerializer(
    serializers.ModelSerializer
):

    class Meta:
        model = Appointment

        fields = [
            "id",
            "appointment_date",
            "start_time",
            "end_time",
            "status",
            "session_type",
            "meeting_link",
            "location",
        ]


from rest_framework import serializers

from therapist.models import TherapistAvailability


class TherapistAvailabilitySerializer(
    serializers.ModelSerializer
):
    class Meta:
        model = TherapistAvailability
        fields = [
            "id",
            "day",
            "enabled",
            "start_time",
            "end_time",
            "session_type",
            "session_duration",
            "max_patients",
            "created_at",
            "updated_at",
        ]