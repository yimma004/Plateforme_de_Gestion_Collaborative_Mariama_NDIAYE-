from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.utils import timezone
from tasks.models import Task
from projects.models import Project
from accounts.models import CustomUser
from datetime import date


def compute_prime(user, year=None, quarter=None):
    """Calculate the prime for a teacher based on on-time task completion."""
    if year is None:
        year = timezone.now().year

    tasks_qs = Task.objects.filter(assigned_to=user, status='done')

    if quarter:
        quarter_months = {
            1: (1, 3), 2: (4, 6), 3: (7, 9), 4: (10, 12)
        }
        start_m, end_m = quarter_months[quarter]
        tasks_qs = tasks_qs.filter(
            deadline__year=year,
            deadline__month__gte=start_m,
            deadline__month__lte=end_m
        )
    else:
        tasks_qs = tasks_qs.filter(deadline__year=year)

    total = tasks_qs.count()
    if total == 0:
        return {'total': 0, 'on_time': 0, 'percentage': 0, 'prime': 0}

    on_time = sum(1 for t in tasks_qs if t.completed_on_time())
    percentage = (on_time / total) * 100

    if percentage == 100:
        prime = 100000
    elif percentage >= 90:
        prime = 30000
    else:
        prime = 0

    return {
        'total': total,
        'on_time': on_time,
        'percentage': round(percentage, 1),
        'prime': prime,
    }


@login_required
def home(request):
    user = request.user
    # Projects accessible to user
    projects = Project.objects.filter(
        Q(creator=user) | Q(members=user)
    ).distinct().annotate(
        total_tasks=Count('tasks', distinct=True),
        done_tasks=Count('tasks', filter=Q(tasks__status='done'), distinct=True),
    )

    # User's tasks with filters
    tasks = Task.objects.filter(
        Q(project__creator=user) | Q(project__members=user) | Q(assigned_to=user)
    ).distinct()

    status_filter = request.GET.get('status', '')
    project_filter = request.GET.get('project', '')
    user_filter = request.GET.get('user', '')
    search_query = request.GET.get('search', '').strip()

    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if project_filter:
        tasks = tasks.filter(project__id=project_filter)
    if user_filter:
        tasks = tasks.filter(assigned_to__id=user_filter)
    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) | Q(description__icontains=search_query)
        )

    # Kanban columns
    all_tasks = tasks
    todo_tasks = all_tasks.filter(status='todo')
    inprogress_tasks = all_tasks.filter(status='inprogress')
    done_tasks = all_tasks.filter(status='done')

    # Quick stats
    total_tasks = all_tasks.count()
    completed_count = done_tasks.count()
    completion_rate = round((completed_count / total_tasks * 100) if total_tasks > 0 else 0, 1)

    # Prime for current user (teachers)
    prime_data = None
    if user.is_teacher:
        prime_data = compute_prime(user)

    # Upcoming deadlines (next 7 days)
    upcoming = Task.objects.filter(
        Q(assigned_to=user) | Q(project__creator=user),
        status__in=['todo', 'inprogress'],
        deadline__gte=date.today(),
        deadline__lte=date.today()
    ).order_by('deadline')[:5]
    upcoming_count = Task.objects.filter(
        Q(assigned_to=user) | Q(project__creator=user),
        status__in=['todo', 'inprogress'],
        deadline__lt=date.today()
    ).count()

    context = {
        'projects': projects,
        'todo_tasks': todo_tasks,
        'inprogress_tasks': inprogress_tasks,
        'done_tasks': done_tasks,
        'total_tasks': total_tasks,
        'completion_rate': completion_rate,
        'prime_data': prime_data,
        'upcoming_tasks': upcoming,
        'overdue_count': upcoming_count,
        'status_filter': status_filter,
        'project_filter': project_filter,
        'user_filter': user_filter,
        'search_query': search_query,
        'all_projects': projects,
    }
    return render(request, 'dashboard/home.html', context)


@login_required
def statistics(request):
    user = request.user
    year = int(request.GET.get('year', timezone.now().year))

    # Quarterly stats for current user
    quarterly_data = []
    quarter_names = ['T1 (Jan-Mar)', 'T2 (Avr-Jun)', 'T3 (Jul-Sep)', 'T4 (Oct-Déc)']
    quarter_months = {1: (1, 3), 2: (4, 6), 3: (7, 9), 4: (10, 12)}

    for q in range(1, 5):
        start_m, end_m = quarter_months[q]
        q_tasks = Task.objects.filter(
            Q(assigned_to=user) | Q(project__creator=user),
            deadline__year=year,
            deadline__month__gte=start_m,
            deadline__month__lte=end_m,
        ).distinct()
        total = q_tasks.count()
        done = q_tasks.filter(status='done').count()
        on_time = sum(1 for t in q_tasks.filter(status='done') if t.completed_on_time())
        quarterly_data.append({
            'quarter': quarter_names[q - 1],
            'total': total,
            'done': done,
            'on_time': on_time,
            'q_num': q,
        })

    # Annual monthly breakdown
    monthly_data = []
    month_names = ['Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun',
                   'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
    for m in range(1, 13):
        m_tasks = Task.objects.filter(
            Q(assigned_to=user) | Q(project__creator=user),
            deadline__year=year,
            deadline__month=m,
        ).distinct()
        monthly_data.append({
            'month': month_names[m - 1],
            'total': m_tasks.count(),
            'done': m_tasks.filter(status='done').count(),
        })

    # Task status breakdown (pie chart data)
    all_user_tasks = Task.objects.filter(
        Q(assigned_to=user) | Q(project__creator=user)
    ).distinct()
    status_data = {
        'todo': all_user_tasks.filter(status='todo').count(),
        'inprogress': all_user_tasks.filter(status='inprogress').count(),
        'done': all_user_tasks.filter(status='done').count(),
    }

    context = {
        'year': year,
        'quarterly_data': quarterly_data,
        'monthly_data': monthly_data,
        'status_data': status_data,
        'years': range(2024, timezone.now().year + 2),
    }
    return render(request, 'dashboard/statistics.html', context)


@login_required
def prime_evaluation(request):
    """Prime evaluation - shows all teachers and their prime eligibility."""
    if not request.user.is_teacher and not request.user.is_staff:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden("Accès réservé aux professeurs.")

    year = int(request.GET.get('year', timezone.now().year))
    quarter = request.GET.get('quarter', '')

    teachers = CustomUser.objects.filter(role='teacher')
    evaluations = []
    for teacher in teachers:
        data = compute_prime(teacher, year=year, quarter=int(quarter) if quarter else None)
        evaluations.append({
            'teacher': teacher,
            **data,
        })

    # Sort by percentage desc
    evaluations.sort(key=lambda x: x['percentage'], reverse=True)

    total_prime_budget = sum(e['prime'] for e in evaluations)
    count_100k = sum(1 for e in evaluations if e['prime'] == 100000)
    count_30k = sum(1 for e in evaluations if e['prime'] == 30000)

    context = {
        'evaluations': evaluations,
        'year': year,
        'quarter': quarter,
        'years': range(2024, timezone.now().year + 2),
        'total_prime_budget': total_prime_budget,
        'count_100k': count_100k,
        'count_30k': count_30k,
    }
    return render(request, 'dashboard/prime_evaluation.html', context)


def mockups_index(request):
    return render(request, 'dashboard/mockups/index.html')


def mockup_login(request):
    return render(request, 'dashboard/mockups/login_register.html')


def mockup_profile(request):
    return render(request, 'dashboard/mockups/profile_management.html')


def mockup_dashboard(request):
    return render(request, 'dashboard/mockups/dashboard_main.html')


def mockup_project_detail(request):
    return render(request, 'dashboard/mockups/project_detail.html')


def mockup_stats(request):
    return render(request, 'dashboard/mockups/stats_view.html')


def mockup_mobile(request):
    return render(request, 'dashboard/mockups/mobile_dashboard.html')
