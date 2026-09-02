from django.urls import path

from .views import CreateReviewView,ReviewByAppointmentView, AppointmentReviewView


urlpatterns = [
    path(
        "create/<uuid:appointment_id>/",
        CreateReviewView.as_view(),
        name="create-review",
    ),
    path('user/<uuid:appointment_id>/',ReviewByAppointmentView.as_view()),
    path('therapist/<uuid:appointment_id>/',AppointmentReviewView.as_view()),
]