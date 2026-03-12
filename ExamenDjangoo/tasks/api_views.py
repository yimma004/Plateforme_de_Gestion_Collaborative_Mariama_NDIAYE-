from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from django.db.models import Q
from .models import Task
from .serializers import TaskSerializer


class IsCreatorOrAssignedForTask(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.project.creator_id == request.user.id or obj.assigned_to_id == request.user.id


class TaskListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(
            Q(project__creator=user) | Q(project__members=user) | Q(assigned_to=user)
        ).distinct()

    def perform_create(self, serializer):
        project = serializer.validated_data.get('project')
        if not project or project.creator_id != self.request.user.id:
            raise PermissionDenied("Seul le createur du projet peut creer une tache.")
        serializer.save(created_by=self.request.user)


class TaskDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsCreatorOrAssignedForTask]

    def get_queryset(self):
        user = self.request.user
        return Task.objects.filter(
            Q(project__creator=user) | Q(project__members=user) | Q(assigned_to=user)
        ).distinct()

    def perform_update(self, serializer):
        task = self.get_object()
        if task.project.creator_id != self.request.user.id:
            allowed_keys = {'status'}
            sent_keys = set(self.request.data.keys()) - {'csrfmiddlewaretoken'}
            if not sent_keys.issubset(allowed_keys):
                raise PermissionDenied("Un membre assigne ne peut modifier que le statut de sa tache.")
        serializer.save()
