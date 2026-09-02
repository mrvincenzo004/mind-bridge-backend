from channels.db import database_sync_to_async
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import (
    InvalidToken,
    TokenError,
)

from users.models import User
from django.conf import settings


@database_sync_to_async
def get_user_from_token(token):

    try:

        access_token = AccessToken(token)

        user_id = access_token["user_id"]

        return User.objects.get(
            id=user_id
        )

    except (
        InvalidToken,
        TokenError,
        User.DoesNotExist,
        KeyError,
    ):

        return None
    
class JWTAuthMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(
        self,
        scope,
        receive,
        send,
    ):

        scope = dict(scope)

        print("=" * 50)
        print("JWT MIDDLEWARE")

        headers = dict(
            scope.get("headers", [])
        )

        print(
            "HEADERS:",
            headers
        )

        cookie_header = headers.get(
            b"cookie",
            b""
        ).decode()

        print(
            "COOKIE HEADER:",
            cookie_header
        )

        token = None

        for cookie in cookie_header.split(";"):

            cookie = cookie.strip()

            if cookie.startswith(
                f"{settings.AUTH_COOKIE}="
            ):

                token = cookie.split(
                    "=",
                    1
                )[1]

                break

        print(
            "TOKEN FOUND:",
            bool(token)
        )

        if token:

            print(
                "TOKEN:",
                token[:30],
                "..."
            )

            user = await get_user_from_token(
                token
            )

            print(
                "AUTHENTICATED USER:",
                user
            )

            scope["user"] = user

        else:

            print(
                "NO ACCESS COOKIE FOUND"
            )

            scope["user"] = None

        print("=" * 50)

        return await self.app(
            scope,
            receive,
            send,
        )


# class JWTAuthMiddleware:

#     def __init__(self, app):

#         self.app = app

#     async def __call__(
#         self,
#         scope,
#         receive,
#         send,
#     ):

#         scope = dict(scope)

#         headers = dict(
#             scope.get("headers", [])
#         )

#         cookie_header = headers.get(
#             b"cookie",
#             b""
#         ).decode()

#         token = None

#         for cookie in cookie_header.split(";"):

#             cookie = cookie.strip()

#             if cookie.startswith(
#                 f"{settings.AUTH_COOKIE}="
#             ):

#                 token = cookie.split(
#                     "=",
#                     1
#                 )[1]

#                 break

#         if token:

#             user = await get_user_from_token(
#                 token
#             )

#             scope["user"] = user

#         else:

#             scope["user"] = None

#         return await self.app(
#             scope,
#             receive,
#             send,
#         )