from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from users.models import User
from therapist.models import Therapist
from appointment.models import Appointment

import uuid


class Review(models.Model):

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
        related_name="reviews_given",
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
        related_name="reviews",
    )

    # --------------------------------
    # Appointment
    # --------------------------------

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name="review",
    )

    # --------------------------------
    # Rating
    # --------------------------------

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ]
    )

    # --------------------------------
    # Review Comment
    # --------------------------------

    comment = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Created At
    # --------------------------------

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    # --------------------------------
    # Updated At
    # --------------------------------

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
            f"{self.rating}/5"
        )