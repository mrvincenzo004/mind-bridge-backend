from django.db import models
from users.models import User
import uuid


class Patient(models.Model):
    MARITAL_STATUS = [
        ("SINGLE", "Single"),
        ("MARRIED", "Married"),
        ("DIVORCED", "Divorced"),
        ("WIDOWED", "Widowed"),
    ]

    EMPLOYMENT_STATUS = [
        ("STUDENT", "Student"),
        ("EMPLOYED", "Employed"),
        ("UNEMPLOYED", "Unemployed"),
        ("SELF_EMPLOYED", "Self Employed"),
        ("RETIRED", "Retired"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="patient_profile"
    )

    emergency_contact_name = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    emergency_contact_phone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    

    occupation = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    marital_status = models.CharField(
        max_length=20,
        choices=MARITAL_STATUS,
        blank=True,
        null=True
    )

    employment_status = models.CharField(
        max_length=30,
        choices=EMPLOYMENT_STATUS,
        blank=True,
        null=True
    )

    medical_conditions = models.TextField(
        blank=True,
        null=True
    )

    medications = models.TextField(
        blank=True,
        null=True
    )

    allergies = models.TextField(
        blank=True,
        null=True
    )

    mental_health_history = models.TextField(
        blank=True,
        null=True
    )

    therapy_goals = models.TextField(
        blank=True,
        null=True
    )

    preferred_language = models.CharField(
        max_length=50,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.user.email
