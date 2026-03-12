from django.db import models
from django.conf import settings


class Project(models.Model):
    name = models.CharField(max_length=200, verbose_name='Nom du projet')
    description = models.TextField(blank=True, verbose_name='Description')
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_projects',
        verbose_name='Créateur'
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through='ProjectMember',
        related_name='joined_projects',
        verbose_name='Membres'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Projet'
        verbose_name_plural = 'Projets'
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def is_creator(self, user):
        return self.creator == user

    def is_member(self, user):
        return self.members.filter(pk=user.pk).exists() or self.creator == user


class ProjectMember(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, verbose_name='Projet')
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name='Utilisateur'
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Membre du projet'
        verbose_name_plural = 'Membres du projet'
        unique_together = ('project', 'user')

    def __str__(self):
        return f"{self.user} → {self.project}"
