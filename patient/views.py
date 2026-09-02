from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.db.models import Q
from therapist.models import Therapist
from .serializer import TherapistListSerializer

class TherapistListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        # Base Queryset: Only fetch verified and active therapists
        print(Therapist.objects.count())
        queryset = Therapist.objects.select_related("user").all()
        print(queryset.count())

        # 1. Search (Keyword in Name, Biography, or Hospital)
        search_query = request.query_params.get("search", "").strip()
        if search_query:
            queryset = queryset.filter(
                Q(user__first_name__icontains=search_query) |
                Q(user__last_name__icontains=search_query) |
                Q(biography__icontains=search_query) |
                Q(hospital__icontains=search_query)
            )

        # 2. Specialization (JSON list field lookup)
        specialization = request.query_params.get("specialization", "").strip()
        if specialization and specialization.lower() != "all":
            # For JSONField / ArrayField containing strings
            queryset = queryset.filter(specialization__icontains=specialization)

        # 3. Session Type (ONLINE, IN_PERSON, BOTH)
        session_type = request.query_params.get("session_type", "").strip()
        if session_type and session_type.lower() != "all":
            queryset = queryset.filter(session_type__iexact=session_type)

        # 4. Gender Preference
        gender = request.query_params.get("gender", "").strip()
        if gender and gender.lower() not in ["no preference", "all", ""]:
            queryset = queryset.filter(user__gender__iexact=gender)

        # 5. Language (JSON list field lookup)
        language = request.query_params.get("language", "").strip()
        if language and language.lower() != "all":
            queryset = queryset.filter(languages__icontains=language)

        # 6. Experience Range
        experience = request.query_params.get("experience", "").strip()
        if experience and experience.lower() != "any":
            if experience == "0-2":
                queryset = queryset.filter(years_of_experience__lte=2)
            elif experience == "3-5":
                queryset = queryset.filter(years_of_experience__gte=3, years_of_experience__lte=5)
            elif experience == "5-10":
                queryset = queryset.filter(years_of_experience__gte=5, years_of_experience__lte=10)
            elif experience == "10+":
                queryset = queryset.filter(years_of_experience__gte=10)

        # 7. Price Range
        price_range = request.query_params.get("price", "").strip()
        if price_range and price_range.lower() != "any":
            if price_range == "500-1000":
                queryset = queryset.filter(consultation_fee__gte=500, consultation_fee__lte=1000)
            elif price_range == "1000-2000":
                queryset = queryset.filter(consultation_fee__gte=1000, consultation_fee__lte=2000)
            elif price_range == "2000+":
                queryset = queryset.filter(consultation_fee__gte=2000)

        # 8. City / Location
        city = request.query_params.get("city", "").strip()
        if city:
            queryset = queryset.filter(
                Q(clinic_address__icontains=city) | Q(hospital__icontains=city)
            )

        serializer = TherapistListSerializer(queryset, many=True)
        return Response(
            {
                "success": True,
                "count": queryset.count(),
                "data": serializer.data,
            },
            status=status.HTTP_200_OK,
        )