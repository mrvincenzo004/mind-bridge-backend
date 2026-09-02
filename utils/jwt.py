from rest_framework_simplejwt.tokens import RefreshToken
from django.conf import settings
from rest_framework.response import Response


def create_auth_response(
    user,
    message="Success",
    status_code=200,
    success=True
):

    # --------------------------------
    # Generate tokens
    # --------------------------------

    refresh = RefreshToken.for_user(user)
    access = refresh.access_token

    # --------------------------------
    # Create response
    # --------------------------------

    response = Response(
        {
            "message": message,

            "user": {
                "id": str(user.id),
                "email": user.email,
                "role": user.role,
                "first_name":user.first_name,
                "last_name":user.last_name,
            },

            "success": success,
        },
        status=status_code,
    )

    # --------------------------------
    # Access Cookie
    # --------------------------------

    response.set_cookie(
        key=settings.AUTH_COOKIE,
        value=str(access),

        max_age=settings.AUTH_COOKIE_ACCESS_MAX_AGE,

        path=settings.AUTH_COOKIE_PATH,

        secure=settings.AUTH_COOKIE_SECURE,

        httponly=settings.AUTH_COOKIE_HTTP_ONLY,

        samesite=settings.AUTH_COOKIE_SAMESITE,
    )

    # --------------------------------
    # Refresh Cookie
    # --------------------------------

    response.set_cookie(
        key=settings.AUTH_REFRESH_COOKIE,
        value=str(refresh),

        max_age=settings.AUTH_COOKIE_REFRESH_MAX_AGE,

        path=settings.AUTH_COOKIE_PATH,

        secure=settings.AUTH_COOKIE_SECURE,

        httponly=settings.AUTH_COOKIE_HTTP_ONLY,

        samesite=settings.AUTH_COOKIE_SAMESITE,
    )

    return response



