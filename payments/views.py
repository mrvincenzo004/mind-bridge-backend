import stripe

from django.conf import settings
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

from utils.mark_payment import mark_pending_payments_as_paid

from .models import Payment
from appointment.models import Appointment
from decimal import Decimal
from django.db import transaction
stripe.api_key = settings.STRIPE_SECRET_KEY



from decimal import Decimal

import stripe

from django.conf import settings
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from appointment.models import Appointment
from .models import Payment


class CreateCheckoutSessionView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        appointment_id = request.data.get(
            "appointment_id"
        )

        if not appointment_id:
            return Response(
                {
                    "success": False,
                    "message": "Appointment ID is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        appointment = get_object_or_404(
            Appointment,
            id=appointment_id,
        )

        # --------------------------------
        # Patient ownership
        # --------------------------------

        if appointment.patient != request.user:
            return Response(
                {
                    "success": False,
                    "message": "You cannot pay for this appointment.",
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        # --------------------------------
        # Appointment must be pending payment
        # --------------------------------

        if appointment.status != "PENDING_PAYMENT":
            return Response(
                {
                    "success": False,
                    "message": "This appointment cannot be paid for.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # --------------------------------
        # Existing payment
        # --------------------------------

        payment = Payment.objects.filter(
            appointment=appointment
        ).first()

        if payment:

            if payment.payment_status == "PAID":
                return Response(
                    {
                        "success": False,
                        "message": "Appointment is already paid.",
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # --------------------------------
        # Create Payment
        # --------------------------------

        if not payment:

            amount = appointment.consultation_fee

            platform_fee = (
                amount * Decimal("0.10")
            )

            therapist_amount = (
                amount - platform_fee
            )

            payment = Payment.objects.create(

                patient=request.user,

                therapist=appointment.therapist,

                appointment=appointment,

                amount=amount,

                platform_fee=platform_fee,

                therapist_amount=therapist_amount,

                currency=settings.STRIPE_CURRENCY.upper(),

                payment_status="PENDING",

                payout_status="PENDING",
            )

        # --------------------------------
        # Stripe Currency
        # --------------------------------

        currency = (
            settings.STRIPE_CURRENCY.lower()
        )

        # --------------------------------
        # Stripe Amount
        # --------------------------------

        stripe_amount = int(
            payment.amount * 100
        )

        # --------------------------------
        # Create Checkout Session
        # --------------------------------

        checkout_session = (
            stripe.checkout.Session.create(

                mode="payment",

                payment_method_types=[
                    "card"
                ],

                line_items=[
                    {
                        "price_data": {

                            "currency":
                                currency,

                            "product_data": {
                                "name":
                                    "MindBridge Therapy Session",
                            },

                            "unit_amount":
                                stripe_amount,
                        },

                        "quantity": 1,
                    }
                ],

                metadata={

                    "payment_id":
                        str(payment.id),

                    "appointment_id":
                        str(appointment.id),

                    "patient_id":
                        str(request.user.id),

                    "therapist_id":
                        str(
                            appointment.therapist.id
                        ),
                },

                success_url=(
                    f"{settings.FRONTEND_URL}"
                    "/payment/success"
                    "?session_id={CHECKOUT_SESSION_ID}"
                ),

                cancel_url=(
                    f"{settings.FRONTEND_URL}"
                    "/payment/cancelled"
                ),
            )
        )

        # --------------------------------
        # Save Stripe Session
        # --------------------------------

        payment.stripe_session_id = (
            checkout_session.id
        )

        payment.save(
            update_fields=[
                "stripe_session_id",
                "updated_at",
            ]
        )

        return Response(
            {
                "success": True,

                "checkout_url":
                    checkout_session.url,

                "session_id":
                    checkout_session.id,
            },
            status=status.HTTP_200_OK,
        )


# class StripeWebhookView(APIView):

#     authentication_classes = []
#     permission_classes = []

#     def post(self, request):

#         print("Webhook hit")

#         payload = request.body
#         sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

#         # =====================================================
#         # 1. Verify Stripe webhook
#         # =====================================================

#         try:
#             event = stripe.Webhook.construct_event(
#                 payload,
#                 sig_header,
#                 settings.STRIPE_WEBHOOK_SECRET,
#             )

#         except ValueError:
#             print("Invalid payload")

#             return Response(
#                 {"received": False},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         except stripe.error.SignatureVerificationError:
#             print("Invalid Stripe signature")

#             return Response(
#                 {"received": False},
#                 status=status.HTTP_400_BAD_REQUEST,
#             )

#         # =====================================================
#         # 2. Get event information
#         # =====================================================

#         event_type = event["type"]

#         print("Stripe event:", event_type)

#         # =====================================================
#         # 3. Checkout completed
#         # =====================================================

#         if event_type == "checkout.session.completed":

#             session = event["data"]["object"]

#             print("Stripe checkout session:")
#             print(session)

#             # StripeObject -> dictionary
#             session_data = session.to_dict()

#             # -------------------------------------------------
#             # Metadata
#             # -------------------------------------------------

#             metadata = session_data.get("metadata") or {}

#             print("Stripe metadata:", metadata)

#             payment_id = metadata.get("payment_id")
#             appointment_id = metadata.get("appointment_id")

#             print("Payment ID:", payment_id)
#             print("Appointment ID:", appointment_id)

#             # =================================================
#             # 4. Metadata validation
#             # =================================================

#             if not payment_id:

#                 print(
#                     "Payment ID missing from Stripe metadata"
#                 )

#                 return Response(
#                     {
#                         "received": True,
#                         "message": "Payment ID missing.",
#                     },
#                     status=status.HTTP_200_OK,
#                 )

#             # =================================================
#             # 5. Get Payment
#             # =================================================

#             try:

#                 payment = (
#                     Payment.objects
#                     .select_related("appointment")
#                     .get(id=payment_id)
#                 )

#             except Payment.DoesNotExist:

#                 print(
#                     "Payment not found:",
#                     payment_id
#                 )

#                 return Response(
#                     {
#                         "received": True,
#                         "message": "Payment not found.",
#                     },
#                     status=status.HTTP_200_OK,
#                 )

#             # =================================================
#             # 6. Prevent duplicate processing
#             # =================================================

#             if payment.payment_status == "PAID":

#                 print(
#                     "Payment already processed:",
#                     payment.id
#                 )

#                 return Response(
#                     {"received": True},
#                     status=status.HTTP_200_OK,
#                 )

#             # =================================================
#             # 7. Get Stripe Payment Intent
#             # =================================================

#             payment_intent_id = session_data.get(
#                 "payment_intent"
#             )

#             print(
#                 "Stripe Payment Intent:",
#                 payment_intent_id
#             )

#             # =================================================
#             # 8. Update Payment
#             # =================================================

#             payment.payment_status = "PAID"
#             payment.paid_at = timezone.now()

#             payment.stripe_payment_intent_id = (
#                 payment_intent_id
#             )

#             payment.save(
#                 update_fields=[
#                     "payment_status",
#                     "paid_at",
#                     "stripe_payment_intent_id",
#                     "updated_at",
#                 ]
#             )

#             # =================================================
#             # 9. Update Appointment
#             # =================================================

#             appointment = payment.appointment

#             appointment.status = "CONFIRMED"
#             appointment.payment_status = "PAID"
#             appointment.payment_method = "STRIPE"
#             appointment.transaction_id = (
#                 payment_intent_id
#             )

#             appointment.save(
#                 update_fields=[
#                     "status",
#                     "payment_status",
#                     "payment_method",
#                     "transaction_id",
#                     "updated_at",
#                 ]
#             )

#             print(
#                 "===================================="
#             )

#             print(
#                 "Payment completed successfully"
#             )

#             print(
#                 "Payment:",
#                 payment.id
#             )

#             print(
#                 "Appointment:",
#                 appointment.id
#             )

#             print(
#                 "===================================="
#             )

#         # =====================================================
#         # 10. Other events
#         # =====================================================

#         return Response(
#             {
#                 "received": True
#             },
#             status=status.HTTP_200_OK,
#         )


class StripeWebhookView(APIView):

    authentication_classes = []
    permission_classes = []

    def post(self, request):

        print("Webhook hit")

        payload = request.body

        sig_header = request.META.get(
            "HTTP_STRIPE_SIGNATURE"
        )

        # =====================================================
        # 1. Verify Stripe webhook
        # =====================================================

        try:

            event = stripe.Webhook.construct_event(
                payload,
                sig_header,
                settings.STRIPE_WEBHOOK_SECRET,
            )

        except ValueError:

            print("Invalid payload")

            return Response(
                {
                    "received": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except stripe.error.SignatureVerificationError:

            print("Invalid Stripe signature")

            return Response(
                {
                    "received": False,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 2. Event information
        # =====================================================

        event_type = event["type"]

        print(
            "Stripe event:",
            event_type
        )

        # =====================================================
        # 3. TEMPORARY DEVELOPMENT LOGIC
        # =====================================================

        updated_count = mark_pending_payments_as_paid()

        print(
            f"Webhook updated {updated_count} payment(s)"
        )

        # =====================================================
        # 4. Response
        # =====================================================

        return Response(
            {
                "received": True,
                "updated_payments": updated_count,
            },
            status=status.HTTP_200_OK,
        )


class PaymentSuccessView(APIView):

    permission_classes = []
    authentication_classes = []

    def post(self, request):

        # =====================================================
        # 1. Get Stripe Session ID
        # =====================================================

        session_id = request.data.get("session_id")

        if not session_id:
            return Response(
                {
                    "success": False,
                    "message": "Stripe session ID is required.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 2. Retrieve Stripe Checkout Session
        # =====================================================

        try:

            session = stripe.checkout.Session.retrieve(
                session_id
            )

        except stripe.error.StripeError as e:

            return Response(
                {
                    "success": False,
                    "message": "Unable to verify payment.",
                    "error": str(e),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 3. Verify Payment
        # =====================================================

        if session.payment_status != "paid":

            return Response(
                {
                    "success": False,
                    "message": "Payment has not been completed.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 4. Get Appointment ID
        # =====================================================

        metadata = session.metadata.to_dict()
        print(metadata)
        appointment_id=metadata.get("appointment_id")
        

        if not appointment_id:

            return Response(
                {
                    "success": False,
                    "message": (
                        "Appointment information "
                        "was not found."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 5. Find Appointment
        # =====================================================

        try:

            appointment = Appointment.objects.get(
                id=appointment_id
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # =====================================================
        # 6. Verify Appointment Belongs To This Payment
        # =====================================================

        if appointment.status == "CONFIRMED":

            return Response(
                {
                    "success": True,
                    "message": "Appointment is already confirmed.",
                    "appointment_id": str(
                        appointment.id
                    ),
                    "status": appointment.status,
                },
                status=status.HTTP_200_OK,
            )

        # =====================================================
        # 7. Verify Appointment Is Still Pending Payment
        # =====================================================

        if appointment.status != "PENDING_PAYMENT":

            return Response(
                {
                    "success": False,
                    "message": (
                        "This appointment cannot "
                        "be confirmed."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # =====================================================
        # 8. Confirm Appointment
        # =====================================================

        appointment.status = "CONFIRMED"

        appointment.save(
            update_fields=[
                "status",
                "updated_at",
            ]
        )

        # =====================================================
        # 9. Response
        # =====================================================

        return Response(
            {
                "success": True,
                "message": "Payment successful. Appointment confirmed.",
                "appointment_id": str(
                    appointment.id
                ),
                "status": appointment.status,
            },
            status=status.HTTP_200_OK,
        )
        
        

