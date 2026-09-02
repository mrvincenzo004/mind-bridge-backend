from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def send_otp_email(
    *,
    email,
    otp,
    otp_type,
    first_name=None,
):
    """
    Send OTP email for:
    - CREATE_ACCOUNT
    - FORGOT_PASSWORD
    - CHANGE_PASSWORD
    """

    first_name = first_name or "there"

    # ----------------------------------------
    # Email subject
    # ----------------------------------------

    subjects = {
        "CREATE_ACCOUNT": "Verify Your MindBridge Account",
        "FORGOT_PASSWORD": "Reset Your MindBridge Password",
        "CHANGE_PASSWORD": "Verify Your Password Change",
    }

    subject = subjects.get(
        otp_type,
        "MindBridge Verification Code"
    )

    # ----------------------------------------
    # Email title
    # ----------------------------------------

    titles = {
        "CREATE_ACCOUNT": "Verify Your Account",
        "FORGOT_PASSWORD": "Reset Your Password",
        "CHANGE_PASSWORD": "Verify Password Change",
    }

    title = titles.get(
        otp_type,
        "Verification Code"
    )

    # ----------------------------------------
    # Email description
    # ----------------------------------------

    descriptions = {
        "CREATE_ACCOUNT": (
            "Thank you for joining MindBridge. "
            "Please use the verification code below "
            "to complete your account registration."
        ),

        "FORGOT_PASSWORD": (
            "We received a request to reset your MindBridge "
            "account password. Use the verification code below "
            "to continue."
        ),

        "CHANGE_PASSWORD": (
            "We received a request to change your MindBridge "
            "account password. Use the verification code below "
            "to verify this request."
        ),
    }

    description = descriptions.get(
        otp_type,
        "Use the verification code below to continue."
    )

    # ----------------------------------------
    # HTML email
    # ----------------------------------------

    html_content = render_to_string(
        "emails/otp_email.html",
        {
            "first_name": first_name,
            "otp": otp,
            "title": title,
            "description": description,
        }
    )

    # ----------------------------------------
    # Plain text fallback
    # ----------------------------------------

    text_content = f"""
Hello {first_name},

{description}

Your verification code is:

{otp}

This code will expire in 5 minutes.

If you did not request this code, please ignore this email.

Regards,
MindBridge Team
"""

    # ----------------------------------------
    # Send email
    # ----------------------------------------

    email_message = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[email],
    )

    email_message.attach_alternative(
        html_content,
        "text/html",
    )

    email_message.send(
        fail_silently=False
    )