from django.urls import path
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.utils import timezone
from tasks.models import Task
from accounts.models import CustomUser


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def statistics_api(request):
    year = int(request.query_params.get('year', timezone.now().year))
    user = request.user

    teachers = CustomUser.objects.filter(role='teacher')
    from dashboard.views import compute_prime
    evaluations = []
    for teacher in teachers:
        data = compute_prime(teacher, year=year)
        evaluations.append({
            'id': teacher.id,
            'name': teacher.get_full_name() or teacher.username,
            **data,
        })

    return Response({
        'year': year,
        'teacher_evaluations': evaluations,
    })


urlpatterns = [
    path('statistics/', statistics_api, name='api-statistics'),
]
