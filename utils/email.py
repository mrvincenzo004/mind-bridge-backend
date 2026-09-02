from django.core.mail import send_mail
from django.conf import settings


def send_otp_email(email: str, otp: str):
    subject = "MindBridge - Verify your email"

    message = f"""
Hello,

Your MindBridge verification code is:

{otp}

This OTP will expire in 5 minutes.

If you didn't request this code, please ignore this email.

Regards,
MindBridge Team
"""

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False,
    )