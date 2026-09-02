from django.urls import path
from .views import TherapistListView
urlpatterns = [
    path("find-therapist/",TherapistListView.as_view(),name="find-therapist")
]
