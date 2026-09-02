from django.db import models
from django.core.exceptions import ValidationError

from users.models import User
from therapist.models import Therapist
from appointment.models import Appointment

import uuid


class Message(models.Model):

    # --------------------------------
    # Message Type
    # --------------------------------

    MESSAGE_TYPE_CHOICES = [
        ("TEXT", "Text"),
        ("IMAGE", "Image"),
        ("FILE", "File"),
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
    # Appointment
    # --------------------------------

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name="messages",
        blank=True,
        null=True,
    )

    # --------------------------------
    # Sender
    # --------------------------------

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_messages",
    )

    # --------------------------------
    # Receiver
    # --------------------------------

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_messages",
    )

    # --------------------------------
    # Message Content
    # --------------------------------

    content = models.TextField(
        blank=True,
        null=True,
    )

    # --------------------------------
    # Message Type
    # --------------------------------

    message_type = models.CharField(
        max_length=20,
        choices=MESSAGE_TYPE_CHOICES,
        default="TEXT",
    )

    # --------------------------------
    # Attachment
    # --------------------------------

    attachment = models.FileField(
        upload_to="messages/attachments/",
        blank=True,
        null=True,
    )

    # --------------------------------
    # Read Status
    # --------------------------------

    is_read = models.BooleanField(
        default=False,
    )

    # --------------------------------
    # Read Time
    # --------------------------------

    read_at = models.DateTimeField(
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
    # Validation
    # --------------------------------

    def clean(self):

        # Sender cannot message themselves
        if self.sender_id == self.receiver_id:
            raise ValidationError(
                "Sender and receiver cannot be the same user."
            )

        # Message must contain text or attachment
        if not self.content and not self.attachment:
            raise ValidationError(
                "Message must contain text or an attachment."
            )

        # Text message should contain text
        if self.message_type == "TEXT" and not self.content:
            raise ValidationError(
                "Text message must contain content."
            )

    # --------------------------------
    # String Representation
    # --------------------------------

    def __str__(self):
        return (
            f"{self.sender.email} → "
            f"{self.receiver.email}"
        )