from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = Review

        fields = [
            "id",
            "patient",
            "therapist",
            "appointment",
            "rating",
            "comment",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "patient",
            "therapist",
            "created_at",
            "updated_at",
        ]

    def validate_rating(self, value):

        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "Rating must be between 1 and 5."
            )

        return value

    def validate_appointment(self, value):

        # -----------------------------------------
        # Appointment must belong to logged-in user
        # -----------------------------------------

        request = self.context.get("request")

        if request and request.user:

            if value.patient != request.user:
                raise serializers.ValidationError(
                    "You can only review your own appointment."
                )

        # -----------------------------------------
        # Appointment must be completed
        # -----------------------------------------

        if value.status != "COMPLETED":
            raise serializers.ValidationError(
                "You can only review a completed appointment."
            )

        # -----------------------------------------
        # Prevent duplicate review
        # -----------------------------------------

        if Review.objects.filter(
            appointment=value
        ).exists():

            raise serializers.ValidationError(
                "This appointment has already been reviewed."
            )

        return value