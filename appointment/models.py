from django.db import models
from django.core.validators import MinValueValidator

from users.models import User
from therapist.models import Therapist

import uuid


class Appointment(models.Model):

    # --------------------------------
    # Appointment Status
    # --------------------------------

    STATUS_CHOICES = [
        ("PENDING_PAYMENT", "Pending Payment"),
        ("CONFIRMED", "Confirmed"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
        ("NO_SHOW", "No Show"),
        ("EXPIRED", "Expired"),
    ]

    # --------------------------------
    # Session Type
    # --------------------------------

    SESSION_TYPE_CHOICES = [
        ("ONLINE", "Online"),
        ("OFFLINE", "Offline"),
    ]

    # --------------------------------
    # Primary Key
    # --------------------------------

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    # --------------------------------
    # Patient
    # --------------------------------

    patient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="patient_appointments",
        limit_choices_to={
            "role": "USER"
        },
    )

    # --------------------------------
    # Therapist
    # --------------------------------

    therapist = models.ForeignKey(
        Therapist,
        on_delete=models.CASCADE,
        related_name="appointments",
    ) 

    # --------------------------------
    # Appointment Date
    # --------------------------------

    appointment_date = models.DateField()

    # --------------------------------
    # Session Start Time
    # --------------------------------

    start_time = models.TimeField()

    # --------------------------------
    # Session End Time
    # --------------------------------

    end_time = models.TimeField()

    # --------------------------------
    # Session Type
    # --------------------------------

    session_type = models.CharField(
        max_length=20,
        choices=SESSION_TYPE_CHOICES,
        default="ONLINE",
    )

    # --------------------------------
    # Appointment Status
    # --------------------------------

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING_PAYMENT",
    )

    # --------------------------------
    # Consultation Fee
    # --------------------------------

    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(0)
        ],
    )

    # --------------------------------
    # Online Meeting Link
    # --------------------------------
    # Used when session_type = ONLINE

    meeting_link = models.URLField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Offline Meeting Location
    # --------------------------------
    # Used when session_type = OFFLINE

    meeting_location = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Patient Notes
    # --------------------------------

    patient_note = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Therapist Notes
    # --------------------------------

    therapist_note = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Appointment Postponement Reason
    # --------------------------------
    # Required when therapist changes
    # appointment date/time.
    #
    # The API/serializer should enforce
    # this condition.

    appointment_postponed_reason = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Cancellation Reason
    # --------------------------------

    cancellation_reason = models.TextField(
        blank=True,
        null=True,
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

    # --------------------------------
    # String Representation
    # --------------------------------

    def __str__(self):
        return (
            f"{self.patient.email} - "
            f"{self.therapist.user.first_name} - "
            f"{self.appointment_date} "
            f"{self.start_time}"
        )