from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Task
from .forms import TaskForm, TaskStatusForm
from projects.models import Project


@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    # Only creator can add tasks
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur du projet peut ajouter des tâches.')
        return redirect('projects:detail', pk=project_pk)

    if request.method == 'POST':
        form = TaskForm(request.POST, project=project, current_user=request.user)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, f'Tâche "{task.title}" créée.')
            return redirect('projects:detail', pk=project_pk)
    else:
        form = TaskForm(project=project, current_user=request.user)
    return render(request, 'tasks/task_form.html', {'form': form, 'project': project, 'action': 'Créer'})


@login_required
def task_update(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project

    # Creator can edit everything; assigned user can only update status
    is_creator = project.is_creator(request.user)
    is_assigned = task.assigned_to == request.user

    if not is_creator and not is_assigned:
        messages.error(request, 'Vous n\'avez pas la permission de modifier cette tâche.')
        return redirect('projects:detail', pk=project.pk)

    if request.method == 'POST':
        if is_creator:
            form = TaskForm(request.POST, instance=task, project=project, current_user=request.user)
        else:
            form = TaskStatusForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            messages.success(request, 'Tâche mise à jour.')
            return redirect('projects:detail', pk=project.pk)
    else:
        if is_creator:
            form = TaskForm(instance=task, project=project, current_user=request.user)
        else:
            form = TaskStatusForm(instance=task)

    return render(request, 'tasks/task_form.html', {
        'form': form,
        'task': task,
        'project': project,
        'action': 'Modifier',
        'is_creator': is_creator,
    })


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    project = task.project
    if not project.is_creator(request.user):
        messages.error(request, 'Seul le créateur peut supprimer des tâches.')
        return redirect('projects:detail', pk=project.pk)
    if request.method == 'POST':
        title = task.title
        task.delete()
        messages.success(request, f'Tâche "{title}" supprimée.')
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'tasks/task_confirm_delete.html', {'task': task, 'project': project})


@login_required
def task_update_status(request, pk):
    """AJAX-friendly quick status update."""
    task = get_object_or_404(Task, pk=pk)
    project = task.project
    is_creator = project.is_creator(request.user)
    is_assigned = task.assigned_to == request.user

    if not is_creator and not is_assigned:
        messages.error(request, 'Permission refusée.')
        return redirect('projects:detail', pk=project.pk)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Task.STATUS_CHOICES):
            task.status = new_status
            task.save()
            messages.success(request, 'Statut mis à jour.')
    return redirect('projects:detail', pk=project.pk)
