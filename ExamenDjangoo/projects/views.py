from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, ProjectMember
from .forms import ProjectForm, AddMemberForm


@login_required
def project_list(request):
    # Projects where user is creator or member
    from django.db.models import Q, Count
    projects = Project.objects.filter(
        Q(creator=request.user) | Q(members=request.user)
    ).distinct().annotate(
        total_tasks=Count('tasks', distinct=True),
        done_tasks=Count('tasks', filter=Q(tasks__status='done'), distinct=True),
    )
    return render(request, 'projects/project_list.html', {'projects': projects})


@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.creator = request.user
            project.save()
            messages.success(request, f'Projet "{project.name}" créé avec succès.')
            return redirect('projects:detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'action': 'Créer'})


@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    # Only members or creator can view
    if not project.is_member(request.user):
        messages.error(request, 'Accès refusé à ce projet.')
        return redirect('projects:list')

    add_member_form = AddMemberForm(project=project)
    tasks = project.tasks.all()

    # Filters
    status_filter = request.GET.get('status', '')
    user_filter = request.GET.get('user', '')
    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if user_filter:
        tasks = tasks.filter(assigned_to__id=user_filter)

    members = list(project.members.all())
    if project.creator not in members:
        members.insert(0, project.creator)

    context = {
        'project': project,
        'tasks': tasks,
        'members': members,
        'add_member_form': add_member_form,
        'status_filter': status_filter,
        'user_filter': user_filter,
        'is_creator': project.is_creator(request.user),
        'task_counts': {
            'total': project.tasks.count(),
            'todo': project.tasks.filter(status='todo').count(),
            'inprogress': project.tasks.filter(status='inprogress').count(),
            'done': project.tasks.filter(status='done').count(),
        }
    }
    return render(request, 'projects/project_detail.html', context)


@login_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur peut modifier ce projet.')
        return redirect('projects:detail', pk=pk)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Projet mis à jour.')
            return redirect('projects:detail', pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'project': project, 'action': 'Modifier'})


@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur peut supprimer ce projet.')
        return redirect('projects:detail', pk=pk)
    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Projet "{name}" supprimé.')
        return redirect('projects:list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})


@login_required
def add_member(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur peut ajouter des membres.')
        return redirect('projects:detail', pk=pk)
    if request.method == 'POST':
        form = AddMemberForm(request.POST, project=project)
        if form.is_valid():
            user = form.cleaned_data['user']
            ProjectMember.objects.get_or_create(project=project, user=user)
            messages.success(request, f'{user} ajouté au projet.')
    return redirect('projects:detail', pk=pk)


@login_required
def remove_member(request, pk, user_pk):
    project = get_object_or_404(Project, pk=pk)
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur peut retirer des membres.')
        return redirect('projects:detail', pk=pk)
    if request.method == 'POST':
        from accounts.models import CustomUser
        user = get_object_or_404(CustomUser, pk=user_pk)
        ProjectMember.objects.filter(project=project, user=user).delete()
        messages.success(request, f'{user} retiré du projet.')
    return redirect('projects:detail', pk=pk)
