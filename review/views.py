from django.db import IntegrityError, transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from appointment.models import Appointment
from review.serializers import ReviewSerializer
from .models import Review


class CreateReviewView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):

        user = request.user

        # ==========================================
        # CHECK USER ROLE
        # ==========================================

        if user.role != "USER":
            return Response(
                {
                    "success": False,
                    "message": "Only patients can create reviews.",
                },
                status=403,
            )

        # ==========================================
        # GET DATA
        # ==========================================

        rating = request.data.get("rating")
        comment = request.data.get("comment")

        # ==========================================
        # VALIDATE RATING
        # ==========================================

        if rating is None:
            return Response(
                {
                    "success": False,
                    "message": "Rating is required.",
                },
                status=400,
            )

        try:
            rating = int(rating)
        except (TypeError, ValueError):

            return Response(
                {
                    "success": False,
                    "message": "Rating must be a number.",
                },
                status=400,
            )

        if rating < 1 or rating > 5:
            return Response(
                {
                    "success": False,
                    "message": "Rating must be between 1 and 5.",
                },
                status=400,
            )

        # ==========================================
        # GET APPOINTMENT
        # ==========================================

        try:

            appointment = (
                Appointment.objects
                .select_related(
                    "therapist",
                    "therapist__user",
                    "patient",
                )
                .get(
                    id=appointment_id
                )
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=404,
            )

        # ==========================================
        # CHECK APPOINTMENT OWNER
        # ==========================================

        if appointment.patient_id != user.id:

            return Response(
                {
                    "success": False,
                    "message": "You are not allowed to review this appointment.",
                },
                status=403,
            )

        # ==========================================
        # CHECK APPOINTMENT STATUS
        # ==========================================

        if appointment.status != "COMPLETED":

            return Response(
                {
                    "success": False,
                    "message": "You can only review a completed appointment.",
                },
                status=400,
            )

        # ==========================================
        # CHECK THERAPIST
        # ==========================================

        if not appointment.therapist:

            return Response(
                {
                    "success": False,
                    "message": "Therapist information is missing.",
                },
                status=400,
            )

        # ==========================================
        # CHECK EXISTING REVIEW
        # ==========================================

        if Review.objects.filter(
            appointment=appointment
        ).exists():

            return Response(
                {
                    "success": False,
                    "message": "You have already reviewed this appointment.",
                },
                status=400,
            )

        # ==========================================
        # VALIDATE COMMENT
        # ==========================================

        if comment is not None:

            if not isinstance(comment, str):

                return Response(
                    {
                        "success": False,
                        "message": "Comment must be text.",
                    },
                    status=400,
                )

            comment = comment.strip()

            if len(comment) > 2000:

                return Response(
                    {
                        "success": False,
                        "message": "Comment cannot exceed 2000 characters.",
                    },
                    status=400,
                )

            if comment == "":
                comment = None

        # ==========================================
        # CREATE REVIEW
        # ==========================================

        try:

            with transaction.atomic():

                review = Review.objects.create(
                    patient=user,
                    therapist=appointment.therapist,
                    appointment=appointment,
                    rating=rating,
                    comment=comment,
                )

        except IntegrityError:

            return Response(
                {
                    "success": False,
                    "message": "This appointment has already been reviewed.",
                },
                status=400,
            )

        # ==========================================
        # RESPONSE
        # ==========================================

        return Response(
            {
                "success": True,
                "message": "Review created successfully.",
                "data": {
                    "id": str(review.id),
                    "appointment": str(
                        review.appointment_id
                    ),
                    "therapist": str(
                        review.therapist_id
                    ),
                    "rating": review.rating,
                    "comment": review.comment,
                    "created_at": review.created_at,
                    "updated_at": review.updated_at,
                },
            },
            status=201,
        )



class ReviewByAppointmentView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):

        user = request.user

        # ==========================================
        # Validate user role
        # ==========================================

        if user.role != "USER":
            return Response(
                {
                    "success": False,
                    "message": "Only patients can view their reviews."
                },
                status=403
            )

        # ==========================================
        # Get review
        # ==========================================

        review = (
            Review.objects
            .select_related(
                "patient",
                "therapist",
                "therapist__user",
                "appointment",
            )
            .filter(
                appointment_id=appointment_id,
                patient=user,
            )
            .first()
        )

        # ==========================================
        # Review does not exist
        # ==========================================

        if not review:
            return Response(
                {
                    "success": False,
                    "message": "Review not found."
                },
                status=404
            )

        # ==========================================
        # Serialize
        # ==========================================

        serializer = ReviewSerializer(review)

        return Response(
            {
                "success": True,
                "data": serializer.data,
            },
            status=200
        )




class AppointmentReviewView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, appointment_id):

        user = request.user

        # ---------------------------------------------
        # Get appointment
        # ---------------------------------------------

        try:
            appointment = (
                Appointment.objects
                .select_related(
                    "patient",
                    "therapist",
                    "therapist__user",
                )
                .get(id=appointment_id)
            )

        except Appointment.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "Appointment not found.",
                },
                status=404,
            )

        # ---------------------------------------------
        # Check authorization
        # ---------------------------------------------

        is_patient = (
            appointment.patient_id == user.id
        )

        is_therapist = (
            appointment.therapist.user_id == user.id
        )

        if not is_patient and not is_therapist:

            return Response(
                {
                    "success": False,
                    "message": "You are not authorized to view this review.",
                },
                status=403,
            )

        # ---------------------------------------------
        # Get review
        # ---------------------------------------------

        try:

            review = Review.objects.get(
                appointment=appointment
            )

        except Review.DoesNotExist:

            return Response(
                {
                    "success": True,
                    "exists": False,
                    "data": None,
                },
                status=200,
            )

        # ---------------------------------------------
        # Return review
        # ---------------------------------------------

        serializer = ReviewSerializer(review)

        return Response(
            {
                "success": True,
                "exists": True,
                "data": serializer.data,
            },
            status=200,
        )        