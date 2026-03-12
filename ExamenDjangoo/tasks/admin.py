from django.contrib import admin
from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'assigned_to', 'status', 'deadline', 'completed_at']
    list_filter = ['status', 'deadline', 'project']
    search_fields = ['title', 'assigned_to__username', 'project__name']
    list_editable = ['status']
