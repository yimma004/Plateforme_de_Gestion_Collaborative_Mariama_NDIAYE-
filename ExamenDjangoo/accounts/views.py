from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm, PasswordChangeForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name() or user.username} ! Votre compte a été créé.')
            return redirect('dashboard:home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue {user.get_full_name() or user.username} !')
            return redirect(request.GET.get('next', 'dashboard:home'))
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Vous avez été déconnecté.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    profile_form = ProfileUpdateForm(instance=request.user)
    password_form = PasswordChangeForm()

    if request.method == 'POST':
        if 'update_profile' in request.POST:
            profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profil mis à jour avec succès.')
                return redirect('accounts:profile')
        elif 'change_password' in request.POST:
            password_form = PasswordChangeForm(request.POST)
            if password_form.is_valid():
                user = request.user
                if user.check_password(password_form.cleaned_data['old_password']):
                    user.set_password(password_form.cleaned_data['new_password1'])
                    user.save()
                    update_session_auth_hash(request, user)
                    messages.success(request, 'Mot de passe modifié avec succès.')
                    return redirect('accounts:profile')
                else:
                    messages.error(request, 'Ancien mot de passe incorrect.')

    # Stats for profile
    from tasks.models import Task
    from projects.models import Project
    user = request.user
    total_tasks = Task.objects.filter(assigned_to=user).count()
    done_tasks = Task.objects.filter(assigned_to=user, status='done').count()
    on_time_tasks = sum(1 for t in Task.objects.filter(assigned_to=user, status='done') if t.completed_on_time())
    created_projects = Project.objects.filter(creator=user).count()

    context = {
        'profile_form': profile_form,
        'password_form': password_form,
        'total_tasks': total_tasks,
        'done_tasks': done_tasks,
        'on_time_tasks': on_time_tasks,
        'created_projects': created_projects,
    }
    return render(request, 'accounts/profile.html', context)
