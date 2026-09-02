from django.db.models import Q

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from appointment.models import Appointment
from messaging.serializer import MessageSerializer
from therapist.models import Therapist
from users.models import User
from rest_framework import status
from .models import Message


class MessageUserListView(APIView):

    permission_classes = [IsAuthenticated]

    def get_profile_image_url(self, request, user):

        profile_image = getattr(
            user,
            "profile_image",
            None
        )

        if not profile_image:
            return None

        try:
            return request.build_absolute_uri(
                profile_image.url
            )
        except (ValueError, AttributeError):
            return None

    def get(self, request):

        user = request.user

        # ==========================================
        # PATIENT
        # ==========================================

        if user.role == "USER":

            appointments = (
                Appointment.objects
                .filter(
                    patient=user,
                    status="CONFIRMED",
                )
                .select_related(
                    "therapist",
                    "therapist__user",
                )
                .order_by(
                    "therapist_id",
                    "-appointment_date",
                    "-start_time",
                )
            )

            users = {}

            for appointment in appointments:

                therapist_user = (
                    appointment
                    .therapist
                    .user
                )

                if therapist_user.id in users:
                    continue

                last_message = (
                    Message.objects
                    .filter(
                        appointment=appointment
                    )
                    .order_by(
                        "-created_at"
                    )
                    .first()
                )

                users[therapist_user.id] = {

                    "id":
                        therapist_user.id,

                    "first_name":
                        therapist_user.first_name,

                    "last_name":
                        therapist_user.last_name,

                    "profile_image":
                        self.get_profile_image_url(
                            request,
                            therapist_user
                        ),

                    "specialization":
                        appointment
                        .therapist
                        .specialization,

                    "appointment_id":
                        appointment.id,

                    "last_message":
                        (
                            last_message.content
                            if last_message
                            else None
                        ),

                    "last_message_time":
                        (
                            last_message.created_at
                            if last_message
                            else None
                        ),
                }

            return Response({
                "success": True,
                "data": list(
                    users.values()
                ),
            })

        # ==========================================
        # THERAPIST
        # ==========================================

        if user.role == "THERAPIST":

            therapist = (
                Therapist.objects
                .filter(
                    user=user
                )
                .first()
            )

            if not therapist:

                return Response(
                    {
                        "success": False,
                        "message":
                            "Therapist profile not found."
                    },
                    status=404
                )

            appointments = (
                Appointment.objects
                .filter(
                    therapist=therapist,
                    status="CONFIRMED",
                )
                .select_related(
                    "patient"
                )
                .order_by(
                    "patient_id",
                    "-appointment_date",
                    "-start_time",
                )
            )

            users = {}

            for appointment in appointments:

                patient = appointment.patient

                if patient.id in users:
                    continue

                last_message = (
                    Message.objects
                    .filter(
                        appointment=appointment
                    )
                    .order_by(
                        "-created_at"
                    )
                    .first()
                )

                users[patient.id] = {

                    "id":
                        patient.id,

                    "first_name":
                        patient.first_name,

                    "last_name":
                        patient.last_name,

                    "profile_image":
                        self.get_profile_image_url(
                            request,
                            patient
                        ),

                    "appointment_id":
                        appointment.id,

                    "last_message":
                        (
                            last_message.content
                            if last_message
                            else None
                        ),

                    "last_message_time":
                        (
                            last_message.created_at
                            if last_message
                            else None
                        ),
                }

            return Response({
                "success": True,
                "data": list(
                    users.values()
                ),
            })

        # ==========================================
        # INVALID ROLE
        # ==========================================

        return Response(
            {
                "success": False,
                "message": "Invalid user role."
            },
            status=400
        )


from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from users.models import User
from messaging.models import Message
from messaging.serializer import MessageSerializer


class UserConversationMessageView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):

        current_user = request.user

        # ==========================================
        # Get receiver/user from URL
        # ==========================================

        try:
            other_user = User.objects.get(
                id=user_id
            )

        except User.DoesNotExist:

            return Response(
                {
                    "success": False,
                    "message": "User not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        # ==========================================
        # Get messages between both users
        # ==========================================

        messages = (
            Message.objects
            .filter(
                Q(
                    sender=current_user,
                    receiver=other_user,
                )
                |
                Q(
                    sender=other_user,
                    receiver=current_user,
                )
            )
            .select_related(
                "sender",
                "receiver",
                "appointment",
            )
            .order_by("created_at")
        )

        # ==========================================
        # Serialize
        # ==========================================

        serializer = MessageSerializer(
            messages,
            many=True,
        )

        return Response(
            {
                "success": True,
                "count": messages.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )