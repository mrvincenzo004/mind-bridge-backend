# from rest_framework_simplejwt.authentication import JWTAuthentication

# from django.conf import settings

# class CustomJWTAuthentication(JWTAuthentication):
#     def authenticate(self, request):
#         try:
#             header=self.get_header(request)
#             if(header is None):
#                 rew_token=request.COOKIES.get(settings.AUTH_COOKIE)
#                 print(raw_token)
#             else:
#                 raw_token=self.get_raw_token(header)
#             print("token: ",raw_token)
#             if(raw_token is None):
#                 return None
#             validate_token=self.get_validated_token(raw_token)
#             return self.get_user(validate_token),validate_token   
#         except:
#             return None



from rest_framework_simplejwt.authentication import JWTAuthentication
from django.conf import settings


class CustomJWTAuthentication(JWTAuthentication):

    def authenticate(self, request):

        # -----------------------------
        # 1. Check Authorization Header
        # -----------------------------

        header = self.get_header(request)

        if header is not None:

            raw_token = self.get_raw_token(header)

        # -----------------------------
        # 2. If no header, check Cookie
        # -----------------------------

        else:

            raw_token = request.COOKIES.get(
                settings.AUTH_COOKIE
            )

        # -----------------------------
        # 3. No token
        # -----------------------------
        if raw_token is None:
            return None

        # -----------------------------
        # 4. Validate Token
        # -----------------------------
 
        try:

            validated_token = (
                self.get_validated_token(
                    raw_token
                )
            )

            # -----------------------------
            # 5. Get User
            # -----------------------------

            user = self.get_user(
                validated_token
            )

            return (
                user,
                validated_token,
            )

        except Exception as e:

            print(
                "JWT Authentication Error:",
                e
            )

            return None