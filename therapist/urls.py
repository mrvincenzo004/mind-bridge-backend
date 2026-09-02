from django.urls import path

from .views import TherapistSearchView,PendingTherapistsView, ApproveTherapistView, RejectTherapistView, TherapistProfileView, TherapistAvailabilityView,TherapistAvailabilityUpdateView,TherapistDashboardView,TherapistFinalProfileView

urlpatterns = [
    path(
        "find/",
        TherapistSearchView.as_view(),
        name="therapist-search",
    ),
    path('all-pending/',PendingTherapistsView.as_view()),
    path('accept/<uuid:therapist_id>/',ApproveTherapistView.as_view()),
    path('reject/<uuid:therapist_id>/',RejectTherapistView.as_view()),
    path('profile/<uuid:therapist_id>/',TherapistProfileView.as_view()),
    path('availability/',TherapistAvailabilityView.as_view()),
    path('update/availability/',TherapistAvailabilityUpdateView.as_view()),
    path('dashboard/',TherapistDashboardView.as_view()),
    path('final/profile/',TherapistFinalProfileView.as_view()),
]