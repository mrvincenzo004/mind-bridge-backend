import uuid

from django.db import models
from django.core.validators import MinValueValidator

from users.models import User
from therapist.models import Therapist
from appointment.models import Appointment


class Payment(models.Model):

    # --------------------------------
    # Payment Status
    # --------------------------------

    PAYMENT_STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PROCESSING", "Processing"),
        ("PAID", "Paid"),
        ("FAILED", "Failed"),
        ("REFUNDED", "Refunded"),
    ]

    # --------------------------------
    # Payout Status
    # --------------------------------

    PAYOUT_STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PROCESSING", "Processing"),
        ("PAID", "Paid"),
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
        on_delete=models.PROTECT,
        related_name="payments_made",
        limit_choices_to={
            "role": "USER",
        },
    )

    # --------------------------------
    # Therapist
    # --------------------------------

    therapist = models.ForeignKey(
        Therapist,
        on_delete=models.PROTECT,
        related_name="payments_received",
    )

    # --------------------------------
    # Appointment
    # --------------------------------

    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.PROTECT,
        related_name="payment",
    )

    # --------------------------------
    # Total Amount Paid by Patient
    # --------------------------------

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ],
    )

    # --------------------------------
    # Platform Fee
    # --------------------------------

    platform_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[
            MinValueValidator(0),
        ],
    )

    # --------------------------------
    # Amount Belonging to Therapist
    # --------------------------------

    therapist_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[
            MinValueValidator(0),
        ],
    )

    # --------------------------------
    # Currency
    # --------------------------------

    currency = models.CharField(
        max_length=10,
        default="NPR",
    )

    # --------------------------------
    # Stripe Checkout Session
    # --------------------------------

    stripe_session_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
    )

    # --------------------------------
    # Stripe Payment Intent
    # --------------------------------

    stripe_payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        blank=True,
        null=True,
    )

    # --------------------------------
    # Payment Status
    # --------------------------------

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="PENDING",
    )

    # --------------------------------
    # Therapist Payout Status
    # --------------------------------

    payout_status = models.CharField(
        max_length=20,
        choices=PAYOUT_STATUS_CHOICES,
        default="PENDING",
    )

    # --------------------------------
    # Manual Payout Reference
    # --------------------------------

    payout_reference = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    # --------------------------------
    # Payout Date
    # --------------------------------

    payout_date = models.DateTimeField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Payment Date
    # --------------------------------

    paid_at = models.DateTimeField(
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
            f"{self.therapist.user.email} - "
            f"{self.amount} {self.currency}"
        )