import jwt
from jwt import PyJWKClient
from django.conf import settings
from rest_framework.exceptions import AuthenticationFailed

AUTH0_DOMAIN = settings.AUTH0_DOMAIN
AUTH0_AUDIENCE = settings.AUTH0_AUDIENCE
ALGORITHMS = ["RS256"]


def verify_auth0_token(token: str):
    """
    Verifies an Auth0 JWT access token and returns the decoded payload.
    Raises AuthenticationFailed if invalid.
    """

    try:
        jwks_client = PyJWKClient(
            f"https://{AUTH0_DOMAIN}/.well-known/jwks.json"
        )

        signing_key = jwks_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=ALGORITHMS,
            audience=AUTH0_AUDIENCE,
            issuer=f"https://{AUTH0_DOMAIN}/",
        )

        return payload

    except Exception:
        raise AuthenticationFailed("Invalid Auth0 token")