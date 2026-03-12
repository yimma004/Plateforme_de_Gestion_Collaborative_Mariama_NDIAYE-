from rest_framework import serializers
from .models import Task
from accounts.serializers import UserSerializer
from projects.serializers import ProjectSerializer
from accounts.models import CustomUser


class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(
        source='assigned_to',
        queryset=CustomUser.objects.all(),
        allow_null=True,
        required=False
    )
    created_by = UserSerializer(read_only=True)
    is_overdue = serializers.SerializerMethodField()
    completed_on_time = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'deadline', 'status', 'status_display',
            'project', 'assigned_to', 'assigned_to_id', 'created_by',
            'created_at', 'completed_at', 'is_overdue', 'completed_on_time',
        ]
        read_only_fields = ['id', 'created_by', 'created_at', 'completed_at']

    def get_is_overdue(self, obj):
        return obj.is_overdue()

    def get_completed_on_time(self, obj):
        return obj.completed_on_time()

    def validate(self, attrs):
        request = self.context.get('request')
        project = attrs.get('project') or getattr(self.instance, 'project', None)
        assigned_to = attrs.get('assigned_to', getattr(self.instance, 'assigned_to', None))

        if request is None or project is None:
            return attrs

        if not project.is_member(request.user):
            raise serializers.ValidationError("Vous n'etes pas membre de ce projet.")

        if assigned_to:
            is_member = project.members.filter(pk=assigned_to.pk).exists()
            is_creator = assigned_to.pk == project.creator_id
            if not (is_member or is_creator):
                raise serializers.ValidationError("L'utilisateur assigne doit appartenir au projet.")

            if request.user.is_student and assigned_to.is_teacher:
                raise serializers.ValidationError("Un etudiant ne peut pas assigner une tache a un professeur.")

        return attrs
