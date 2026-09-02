# from rest_framework import serializers
# from .models import User
# from patient.serializer import PatientSerializer


# class SignupSerializer(serializers.ModelSerializer):
#     # -----------------------
#     # Auth fields
#     # -----------------------
#     password = serializers.CharField(
#         write_only=True,
#         required=False,
#         allow_blank=True,
#         min_length=8,
#     )

#     confirm_password = serializers.CharField(
#         write_only=True,
#         required=False,
#         allow_blank=True,
#     )

#     otp = serializers.CharField(
#         write_only=True,
#         required=False,
#         allow_blank=True,
#     )

#     # -----------------------
#     # Patient fields
#     # -----------------------

#     profile_image = serializers.ImageField(
#         required=False,
#         allow_null=True,
#     )

#     occupation = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     employment_status = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     marital_status = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     preferred_language = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     therapy_goals = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     medical_conditions = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     medications = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     allergies = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     mental_health_history = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     emergency_contact_name = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     emergency_contact_phone = serializers.CharField(
#         required=False,
#         allow_blank=True,
#     )

#     class Meta:
#         model = User

#         fields = [
#             # User
#             "first_name",
#             "last_name",
#             "email",
#             "password",
#             "confirm_password",
#             "phone",
#             "gender",
#             "date_of_birth",
#             "country",
#             "city",
#             "role",
#             "auth_provider",
#             "auth0_id",

#             # Patient
#             "profile_image",
#             "occupation",
#             "employment_status",
#             "marital_status",
#             "preferred_language",
#             "therapy_goals",
#             "medical_conditions",
#             "medications",
#             "allergies",
#             "mental_health_history",
#             "emergency_contact_name",
#             "emergency_contact_phone",

#             # Extra
#             "otp",
#         ]

#     def validate(self, attrs):
#         provider = attrs.get("auth_provider", "LOCAL")

#         if provider == "LOCAL":

#             password = attrs.get("password")
#             confirm_password = attrs.pop("confirm_password", None)

#             if not password:
#                 raise serializers.ValidationError({
#                     "password": "Password is required."
#                 })

#             if password != confirm_password:
#                 raise serializers.ValidationError({
#                     "confirm_password": "Passwords do not match."
#                 })

#             if not attrs.get("otp"):
#                 raise serializers.ValidationError({
#                     "otp": "OTP is required."
#                 })

#         return attrs

#     def create(self, validated_data):
#         # Remove fields that don't belong to User
#         validated_data.pop("confirm_password", None)
#         validated_data.pop("otp", None)

#         patient_fields = [
#             "profile_image",
#             "occupation",
#             "employment_status",
#             "marital_status",
#             "preferred_language",
#             "therapy_goals",
#             "medical_conditions",
#             "medications",
#             "allergies",
#             "mental_health_history",
#             "emergency_contact_name",
#             "emergency_contact_phone",
#         ]

#         for field in patient_fields:
#             validated_data.pop(field, None)

#         password = validated_data.pop("password", None)

#         user = User(**validated_data)

#         if password:
#             user.set_password(password)
#         else:
#             user.set_unusable_password()

#         user.save()

#         return user




import json
from rest_framework import serializers
from .models import User
from patient.serializer import PatientSerializer
from therapist.models import Therapist

class SignupSerializer(serializers.ModelSerializer):
    # -----------------------
    # Auth fields
    # -----------------------
    password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
        min_length=4,
    )
    confirm_password = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )
    otp = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True,
    )

    # -----------------------
    # Patient fields
    # -----------------------
    profile_image = serializers.ImageField(required=False, allow_null=True)
    occupation = serializers.CharField(required=False, allow_blank=True)
    employment_status = serializers.CharField(required=False, allow_blank=True)
    marital_status = serializers.CharField(required=False, allow_blank=True)
    preferred_language = serializers.CharField(required=False, allow_blank=True)
    therapy_goals = serializers.CharField(required=False, allow_blank=True)
    medical_conditions = serializers.CharField(required=False, allow_blank=True)
    medications = serializers.CharField(required=False, allow_blank=True)
    allergies = serializers.CharField(required=False, allow_blank=True)
    mental_health_history = serializers.CharField(required=False, allow_blank=True)
    emergency_contact_name = serializers.CharField(required=False, allow_blank=True)
    emergency_contact_phone = serializers.CharField(required=False, allow_blank=True)

    # -----------------------
    # Therapist fields
    # -----------------------
    title = serializers.CharField(required=False, allow_blank=True)
    license_number = serializers.CharField(required=False, allow_blank=True)
    years_of_experience = serializers.IntegerField(required=False, allow_null=True)
    specialization = serializers.JSONField(required=False)
    qualifications = serializers.JSONField(required=False)
    languages = serializers.JSONField(required=False)
    consultation_fee = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, allow_null=True
    )
    session_type = serializers.CharField(required=False, allow_blank=True)
    hospital = serializers.CharField(required=False, allow_blank=True)
    clinic_address = serializers.CharField(required=False, allow_blank=True)
    biography = serializers.CharField(required=False, allow_blank=True)
    certificate = serializers.FileField(required=False, allow_null=True)
    resume = serializers.FileField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            # User
            "first_name",
            "last_name",
            "email",
            "password",
            "confirm_password",
            "phone",
            "gender",
            "date_of_birth",
            "country",
            "city",
            "role",
            "auth_provider",
            "auth0_id",
            # Patient
            "profile_image",
            "occupation",
            "employment_status",
            "marital_status",
            "preferred_language",
            "therapy_goals",
            "medical_conditions",
            "medications",
            "allergies",
            "mental_health_history",
            "emergency_contact_name",
            "emergency_contact_phone",
            # Therapist
            "title",
            "license_number",
            "years_of_experience",
            "specialization",
            "qualifications",
            "languages",
            "consultation_fee",
            "session_type",
            "hospital",
            "clinic_address",
            "biography",
            "certificate",
            "resume",
            # Extra
            "otp",
        ]

    def validate(self, attrs):
        provider = attrs.get("auth_provider", "LOCAL")

        if provider == "LOCAL":
            password = attrs.get("password")
            confirm_password = attrs.pop("confirm_password", None)

            if not password:
                raise serializers.ValidationError({"password": "Password is required."})

            if password != confirm_password:
                raise serializers.ValidationError({"confirm_password": "Passwords do not match."})

            if not attrs.get("otp"):
                raise serializers.ValidationError({"otp": "OTP is required."})

        return attrs

    def create(self, validated_data):
        # Remove non-User fields before saving
        validated_data.pop("confirm_password", None)
        validated_data.pop("otp", None)

        non_user_fields = [
            # Patient
            "occupation",
            "employment_status",
            "marital_status",
            "preferred_language",
            "therapy_goals",
            "medical_conditions",
            "medications",
            "allergies",
            "mental_health_history",
            "emergency_contact_name",
            "emergency_contact_phone",
            # Therapist
            "title",
            "license_number",
            "years_of_experience",
            "specialization",
            "qualifications",
            "languages",
            "consultation_fee",
            "session_type",
            "hospital",
            "clinic_address",
            "biography",
            "certificate",
            "resume",
        ]

        for field in non_user_fields:
            validated_data.pop(field, None)

        password = validated_data.pop("password", None)

        user = User(**validated_data)

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save()
        return user
    



