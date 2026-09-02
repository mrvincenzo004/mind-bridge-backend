from django.db import transaction
from django.utils import timezone

from payments.models import Payment

from django.db import transaction
from django.utils import timezone

from payments.models import Payment


def mark_pending_payments_as_paid():
    """
    TEMPORARY DEVELOPMENT FUNCTION

    Marks all pending payments as PAID
    and their appointments as CONFIRMED.

    DO NOT use this approach in production.
    """

    with transaction.atomic():

        payments = (
            Payment.objects
            .select_related("appointment")
            .filter(
                payment_status="PENDING"
            )
        )

        updated_count = 0

        for payment in payments:

            appointment = payment.appointment

            # ==========================================
            # Update Payment
            # ==========================================

            payment.payment_status = "PAID"
            payment.paid_at = timezone.now()

            payment.save(
                update_fields=[
                    "payment_status",
                    "paid_at",
                    "updated_at",
                ]
            )

            # ==========================================
            # Update Appointment
            # ==========================================

            appointment.status = "CONFIRMED"

            appointment.save(
                update_fields=[
                    "status",
                    "updated_at",
                ]
            )

            updated_count += 1

        print(
            f"Updated {updated_count} payment(s)"
        )

        return updated_count