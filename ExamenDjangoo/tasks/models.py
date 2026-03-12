from django.db import models
from django.conf import settings
from django.utils import timezone


class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'À faire'),
        ('inprogress', 'En cours'),
        ('done', 'Terminé'),
    ]

    title = models.CharField(max_length=200, verbose_name='Titre')
    description = models.TextField(blank=True, verbose_name='Description')
    deadline = models.DateField(verbose_name='Date limite')
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='todo',
        verbose_name='Statut'
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='Projet'
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tasks',
        verbose_name='Assigné à'
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_tasks',
        verbose_name='Créé par'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True, verbose_name='Complété le')

    class Meta:
        verbose_name = 'Tâche'
        verbose_name_plural = 'Tâches'
        ordering = ['deadline', 'status']

    def __str__(self):
        return self.title

    def is_overdue(self):
        return self.deadline < timezone.now().date() and self.status != 'done'

    def completed_on_time(self):
        """Returns True if task was completed before or on deadline."""
        if self.status == 'done' and self.completed_at:
            return self.completed_at.date() <= self.deadline
        return False

    def save(self, *args, **kwargs):
        if self.status == 'done' and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != 'done':
            self.completed_at = None
        super().save(*args, **kwargs)

    def get_status_color(self):
        colors = {
            'todo': 'secondary',
            'inprogress': 'primary',
            'done': 'success',
        }
        return colors.get(self.status, 'secondary')
