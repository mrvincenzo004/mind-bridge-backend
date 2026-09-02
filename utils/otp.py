import random
from users.models import OTPVerification


def generate_otp(email):
    otp = str(random.randint(100000, 999999))

    OTPVerification.objects.create(
        email=email,
        otp=otp
    )

    # send email later (SMTP / SendGrid)
    return otp