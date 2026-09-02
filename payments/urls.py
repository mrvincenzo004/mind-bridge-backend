from django.urls import path

from .views import (
    CreateCheckoutSessionView,
    StripeWebhookView,PaymentSuccessView
)

urlpatterns = [

    path(
        "create-checkout/",
        CreateCheckoutSessionView.as_view(),
    ),

    path(
        "stripe/webhook/",
        StripeWebhookView.as_view(),
    ),
    path('payment-success/',PaymentSuccessView.as_view()),

]