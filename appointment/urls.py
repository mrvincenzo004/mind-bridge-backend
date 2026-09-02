from django.urls import path
from .views import CreateAppointmentView,TherapistAppointmentListView,TherapistAppointmentDashboardView,TherapistAppointmentUpdateView,TherapistAppointmentDetailsView,TherapistAppointmentRescheduleView,TherapistAppointmentCompleteView,UserAppointmentListView,UserAppointmentDetailsView



urlpatterns = [
path('create/',CreateAppointmentView.as_view()),
path('appointments/',TherapistAppointmentListView.as_view()),
path('dashboard/',TherapistAppointmentDashboardView.as_view()),
path('update/<uuid:appointment_id>/',TherapistAppointmentUpdateView.as_view()),
path('details/<uuid:appointment_id>/',TherapistAppointmentDetailsView.as_view()),
path('reschedule/<uuid:appointment_id>/',TherapistAppointmentRescheduleView.as_view()),
path('complete/<uuid:appointment_id>/',TherapistAppointmentCompleteView.as_view()),
path('user/appointments/',UserAppointmentListView.as_view()),
path('user/details/<uuid:appointment_id>/',UserAppointmentDetailsView.as_view()),

]