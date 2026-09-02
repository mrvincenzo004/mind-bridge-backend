from rest_framework import serializers
from .models import Message
class MessageSerializer(
    serializers.ModelSerializer
):

    class Meta:

        model = Message

        fields = [
            "id",
            "appointment",
            "sender",
            "receiver",
            "content",
            "message_type",
            "attachment",
            "is_read",
            "read_at",
            "created_at",
        ]