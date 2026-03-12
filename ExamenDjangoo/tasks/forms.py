from django import forms
from .models import Task
from django.conf import settings


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'deadline', 'status', 'assigned_to']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'deadline': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'assigned_to': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, project=None, current_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import CustomUser
        if project:
            # Only project members (and creator) can be assigned
            members_qs = project.members.all()
            creator_qs = CustomUser.objects.filter(pk=project.creator.pk)
            all_eligible = (members_qs | creator_qs).distinct()

            # RULE: students cannot assign teachers
            if current_user and current_user.is_student:
                all_eligible = all_eligible.filter(role='student')

            self.fields['assigned_to'].queryset = all_eligible
        else:
            self.fields['assigned_to'].queryset = CustomUser.objects.none()


class TaskStatusForm(forms.ModelForm):
    """Simplified form for updating only the task status."""
    class Meta:
        model = Task
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select form-select-sm'}),
        }
