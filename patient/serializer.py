from rest_framework import serializers
from .models import Patient
from users.models import User
from therapist.models import Therapist

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient

        fields = [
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
        ]

    def create(self, validated_data):
        user = validated_data.pop("user")
        return Patient.objects.create(user=user, **validated_data)
    
    

class TherapistUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "gender", "profile_image"]

class TherapistListSerializer(serializers.ModelSerializer):
    user = TherapistUserSerializer(read_only=False)

    class Meta:
        model = Therapist
        fields = [
            "id",
            "user",
            "license_number",
            "specialization",
            "qualifications",
            "languages",
            "years_of_experience",
            "biography",
            "consultation_fee",
            "session_type",
            "hospital",
            "clinic_address",
            "verification_status",
            "rating",
            "total_reviews",
            "total_sessions",
            "is_accepting_patients",
        ]