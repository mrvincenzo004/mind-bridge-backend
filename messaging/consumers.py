import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from .models import Message
from appointment.models import Appointment
from users.models import User


# class MessageConsumer(AsyncJsonWebsocketConsumer):

#     async def connect(self):

#         print("========================================")
#         print("WEBSOCKET CONNECT ATTEMPT")

#         print("SCOPE USER:")
#         print(self.scope.get("user"))

#         print("URL ROUTE:")
#         print(self.scope.get("url_route"))

#         print("HEADERS:")
#         print(self.scope.get("headers"))

#         print("========================================")

#         self.appointment_id = (
#             self.scope["url_route"]["kwargs"]["appointment_id"]
#         )

#         self.user = self.scope.get("user")

#         # ==========================================
#         # Check user
#         # ==========================================

#         if not self.user:

#             print("NO USER IN SCOPE")

#             await self.close(code=4001)

#             return

#         print(
#             "Authenticated user:",
#             self.user
#         )

#         print(
#             "User ID:",
#             self.user.id
#         )

#         print(
#             "Appointment:",
#             self.appointment_id
#         )

#         # ==========================================
#         # Temporary: accept first
#         # ==========================================

#         await self.accept()

#         print("========================================")
#         print("WEBSOCKET ACCEPTED")
#         print("========================================")
        
        
#     async def chat_message(self, event):

#         await self.send_json({
#             "type": "message",
#             "data": event["message"],
#         })

#     # =====================================================
#     # Database
#     # =====================================================

#     @database_sync_to_async
#     def check_appointment_permission(self):

#         try:

#             appointment = (
#                 Appointment.objects
#                 .select_related(
#                     "therapist"
#                 )
#                 .get(
#                     id=self.appointment_id
#                 )
#             )

#         except Appointment.DoesNotExist:

#             return False

#         return (
#             appointment.patient_id == self.user.id
#             or
#             appointment.therapist.user_id == self.user.id
#         )

#     @database_sync_to_async
#     def create_message(self, content):

#         try:

#             appointment = (
#                 Appointment.objects
#                 .select_related(
#                     "patient",
#                     "therapist",
#                     "therapist__user",
#                 )
#                 .get(
#                     id=self.appointment_id
#                 )
#             )

#         except Appointment.DoesNotExist:

#             return None

#         # ==========================================
#         # Determine receiver
#         # ==========================================

#         if appointment.patient_id == self.user.id:

#             receiver = appointment.therapist.user

#         elif appointment.therapist.user_id == self.user.id:

#             receiver = appointment.patient

#         else:

#             return None

#         # ==========================================
#         # Create Message
#         # ==========================================

#         message = Message.objects.create(
#             appointment=appointment,
#             sender=self.user,
#             receiver=receiver,
#             content=content,
#             message_type="TEXT",
#         )

#         return {
#             "id": str(message.id),
#             "appointment_id": str(
#                 appointment.id
#             ),
#             "sender_id": str(
#                 message.sender_id
#             ),
#             "receiver_id": str(
#                 message.receiver_id
#             ),
#             "content": message.content,
#             "message_type": message.message_type,
#             "is_read": message.is_read,
#             "created_at": message.created_at.isoformat(),
#         }


from channels.generic.websocket import AsyncJsonWebsocketConsumer
from channels.db import database_sync_to_async

from .models import Message
from appointment.models import Appointment


class MessageConsumer(AsyncJsonWebsocketConsumer):

    async def connect(self):

        print("=" * 40)
        print("WEBSOCKET CONNECT ATTEMPT")

        self.appointment_id = (
            self.scope["url_route"]["kwargs"]["appointment_id"]
        )

        self.user = self.scope.get("user")

        print("USER:", self.user)
        print("USER ID:", getattr(self.user, "id", None))
        print("APPOINTMENT:", self.appointment_id)

        print("=" * 40)

        # ==========================================
        # Authentication
        # ==========================================

        if not self.user:

            print("NO USER")

            await self.close(code=4001)

            return

        # ==========================================
        # Appointment permission
        # ==========================================

        allowed = await self.check_appointment_permission()

        print(
            "APPOINTMENT ALLOWED:",
            allowed
        )

        if not allowed:

            print("USER NOT ALLOWED")

            await self.close(code=4003)

            return

        # ==========================================
        # Group
        # ==========================================

        self.room_group_name = (
            f"messages_{self.appointment_id}"
        )

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name,
        )

        # ==========================================
        # Accept connection
        # ==========================================

        await self.accept()

        print(
            "WEBSOCKET ACCEPTED:",
            self.user.id
        )

    # ==============================================
    # Disconnect
    # ==============================================

    async def disconnect(self, close_code):

        print(
            "WEBSOCKET DISCONNECTED:",
            close_code
        )

        if hasattr(self, "room_group_name"):

            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name,
            )

    # ==============================================
    # Receive message
    # ==============================================

    async def receive_json(self, content):

        print(
            "WEBSOCKET MESSAGE:",
            content
        )

        message_content = content.get("content")

        if not message_content:

            return

        message_content = message_content.strip()

        if not message_content:

            return

        # ==========================================
        # Save message
        # ==========================================

        message = await self.create_message(
            message_content
        )

        if not message:

            return

        # ==========================================
        # Broadcast message
        # ==========================================

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
            },
        )

    # ==============================================
    # Send message to WebSocket
    # ==============================================

    async def chat_message(self, event):

        await self.send_json({
            "type": "message",
            "data": event["message"],
        })

    # ==============================================
    # Appointment permission
    # ==============================================

    @database_sync_to_async
    def check_appointment_permission(self):

        try:

            appointment = (
                Appointment.objects
                .select_related(
                    "therapist",
                )
                .get(
                    id=self.appointment_id
                )
            )

        except Appointment.DoesNotExist:

            print(
                "Appointment does not exist:",
                self.appointment_id
            )

            return False

        # ==========================================
        # Patient
        # ==========================================

        if appointment.patient_id == self.user.id:

            return True

        # ==========================================
        # Therapist
        # ==========================================

        if appointment.therapist.user_id == self.user.id:

            return True

        return False

    # ==============================================
    # Create message
    # ==============================================

    @database_sync_to_async
    def create_message(self, content):

      try:
  
          appointment = (
              Appointment.objects
              .select_related(
                  "patient",
                  "therapist",
                  "therapist__user",
              )
              .get(
                  id=self.appointment_id
              )
          )
  
      except Appointment.DoesNotExist:
  
          return None
  
      # ==========================================
      # Determine receiver
      # ==========================================
  
      if appointment.patient_id == self.user.id:
  
          receiver = appointment.therapist.user
  
      elif appointment.therapist.user_id == self.user.id:
  
          receiver = appointment.patient
  
      else:
  
          return None
  
      # ==========================================
      # Create Message
      # ==========================================
  
      message = Message.objects.create(
          appointment=appointment,
          sender=self.user,
          receiver=receiver,
          content=content,
          message_type="TEXT",
      )
  
      print(
          "MESSAGE SAVED:",
          message.id
      )
      # ==========================================
# Return same format as REST API
# ==========================================

      return {
      "id": str(message.id),
  
      "appointment": str(
          message.appointment_id
      ),
  
      "sender": str(
          message.sender_id
      ),
  
      "receiver": str(
          message.receiver_id
      ),
  
      "content": message.content,
  
      "message_type": message.message_type,
  
      "attachment": (
          message.attachment.url
          if message.attachment
          else None
      ),
  
      "is_read": message.is_read,
  
      "read_at": (
          message.read_at.isoformat()
          if message.read_at
          else None
      ),
  
      "created_at": (
          message.created_at.isoformat()
      ),
}
      