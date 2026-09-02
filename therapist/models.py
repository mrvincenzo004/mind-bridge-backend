from django.db import models
from users.models import User
import uuid


class Therapist(models.Model):

    VERIFICATION_STATUS = [
        ("PENDING", "Pending"),
        ("APPROVED", "Approved"),
        ("REJECTED", "Rejected"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    # --------------------------------
    # User
    # --------------------------------

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="therapist_profile"
    )

    # --------------------------------
    # Professional Information
    # --------------------------------

    license_number = models.CharField(
        max_length=100,
        unique=True
    )

    specialization = models.JSONField(
        default=list
    )

    qualifications = models.JSONField(
        default=list
    )

    languages = models.JSONField(
        default=list
    )

    years_of_experience = models.PositiveIntegerField(
        default=0
    )

    biography = models.TextField()

    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # --------------------------------
    # Hospital / Clinic
    # --------------------------------

    hospital = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    clinic_address = models.TextField(
        blank=True,
        null=True
    )

    # --------------------------------
    # Documents
    # --------------------------------

    certificate = models.FileField(
        upload_to="therapist/certificates/",
        blank=True,
        null=True
    )

    resume = models.FileField(
        upload_to="therapist/resumes/",
        blank=True,
        null=True
    )

    # --------------------------------
    # Verification
    # --------------------------------

    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default="PENDING"
    )

    # --------------------------------
    # Statistics
    # --------------------------------

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        default=0
    )

    total_reviews = models.PositiveIntegerField(
        default=0
    )

    total_sessions = models.PositiveIntegerField(
        default=0
    )

    # --------------------------------
    # Patient Settings
    # --------------------------------

    is_accepting_patients = models.BooleanField(
        default=True
    )

    # --------------------------------
    # Created / Updated
    # --------------------------------

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Dr. {self.user.first_name}"



class TherapistAvailability(models.Model):

    DAY_CHOICES = [
        ("MONDAY", "Monday"),
        ("TUESDAY", "Tuesday"),
        ("WEDNESDAY", "Wednesday"),
        ("THURSDAY", "Thursday"),
        ("FRIDAY", "Friday"),
        ("SATURDAY", "Saturday"),
        ("SUNDAY", "Sunday"),
    ]

    SESSION_TYPE_CHOICES = [
        ("ONLINE", "Online"),
        ("OFFLINE", "Offline"),
        ("BOTH", "Both"),
    ]

    # --------------------------------
    # Therapist
    # --------------------------------

    therapist = models.ForeignKey(
        Therapist,
        on_delete=models.CASCADE,
        related_name="availabilities",
    )

    # --------------------------------
    # Day
    # --------------------------------

    day = models.CharField(
        max_length=10,
        choices=DAY_CHOICES,
    )

    # --------------------------------
    # ON / OFF
    # --------------------------------

    enabled = models.BooleanField(
        default=True,
    )

    # --------------------------------
    # Working Hours
    # --------------------------------

    start_time = models.TimeField(
        default="10:00",
    )

    end_time = models.TimeField(
        default="19:00",
    )

    # --------------------------------
    # Session Type
    # --------------------------------

    session_type = models.CharField(
        max_length=20,
        choices=SESSION_TYPE_CHOICES,
        default="BOTH",
    )

    # --------------------------------
    # Session Duration
    # --------------------------------

    session_duration = models.PositiveIntegerField(
        default=60,
        help_text="Session duration in minutes.",
    )

    # --------------------------------
    # Maximum Patients
    # --------------------------------

    max_patients = models.PositiveIntegerField(
        default=8,
        help_text="Maximum number of appointments allowed on this day.",
    )

    # --------------------------------
    # Created / Updated
    # --------------------------------

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["day"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "therapist",
                    "day",
                ],
                name="unique_therapist_day_availability",
            )
        ]

    def __str__(self):
        return (
            f"{self.therapist.user.email} - "
            f"{self.day}"
        )