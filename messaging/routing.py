from django.urls import re_path,path

from .consumers import MessageConsumer


websocket_urlpatterns = [
    # path(
    #     r"^ws/messages/(?P<appointment_id>[0-9a-f-]+)/$",
    #     MessageConsumer.as_asgi(),
    # ),
    path('ws/messages/<uuid:appointment_id>/',MessageConsumer.as_asgi()),
]