import os

# ==========================================
# Django settings MUST be configured first
# ==========================================

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "mindbridge_backend.settings",
)


# ==========================================
# Django
# ==========================================

from django.core.asgi import get_asgi_application
django_asgi_app = get_asgi_application()


# ==========================================
# Channels
# ==========================================

from channels.routing import ProtocolTypeRouter, URLRouter
from messaging.middleware import JWTAuthMiddleware
from messaging.routing import websocket_urlpatterns


application = ProtocolTypeRouter({

    # Normal HTTP requests
    "http": django_asgi_app,

    # WebSocket requests
    "websocket": JWTAuthMiddleware(URLRouter(
        websocket_urlpatterns
    ),
    )

})