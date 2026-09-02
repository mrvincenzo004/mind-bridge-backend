from datetime import time

from therapist.models import Therapist
from .models import TherapistAvailability


def create_default_availability(therapist):

    days = [
        "MONDAY",
        "TUESDAY",
        "WEDNESDAY",
        "THURSDAY",
        "FRIDAY",
        "SATURDAY",
        "SUNDAY",
    ]

    availability = []

    for day in days:

        availability.append(
         TherapistAvailability(
         therapist=therapist,
         day=day,
         start_time=time(10, 0),
         end_time=time(19, 0),
         session_duration=60,
         session_type="ONLINE",
         enabled=True,
         max_patients=8,
         )
           
        )

    TherapistAvailability.objects.bulk_create(
        availability
    )