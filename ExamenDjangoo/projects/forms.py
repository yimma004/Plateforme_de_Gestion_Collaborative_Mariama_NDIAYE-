from django import forms
from .models import Project
from django.conf import settings


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du projet'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description du projet'}),
        }


class AddMemberForm(forms.Form):
    user = forms.ModelChoiceField(
        queryset=None,
        label='Ajouter un membre',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, project=None, **kwargs):
        super().__init__(*args, **kwargs)
        from accounts.models import CustomUser
        if project:
            existing = project.members.all()
            self.fields['user'].queryset = CustomUser.objects.exclude(
                pk__in=existing
            ).exclude(pk=project.creator.pk)
        else:
            self.fields['user'].queryset = CustomUser.objects.all()
