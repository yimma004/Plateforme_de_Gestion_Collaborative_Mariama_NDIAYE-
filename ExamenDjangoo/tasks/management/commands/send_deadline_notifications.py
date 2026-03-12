from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta, date
from tasks.models import Task
from django.db.models import Q


class Command(BaseCommand):
    help = 'Envoyer des notifications email pour les tâches approchant la deadline'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=3,
            help='Nombre de jours avant deadline pour notifier (défaut: 3)',
        )

    def handle(self, *args, **options):
        days_before = options['days']
        target_date = date.today() + timedelta(days=days_before)
        
        # Trouver les tâches qui arrivent à échéance dans N jours
        tasks = Task.objects.filter(
            deadline=target_date,
            status__in=['todo', 'inprogress'],  # Pas les tâches terminées
            assigned_to__isnull=False,  # Doit avoir quelqu'un d'assigné
        )

        count = 0
        for task in tasks:
            # Envoyer email à l'utilisateur assigné
            if task.assigned_to and task.assigned_to.email:
                subject = f'⏰ Rappel: {task.title} arrive à échéance dans {days_before} jour(s)'
                message = self._build_email_message(task, days_before)
                
                try:
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL or 'noreply@esmt-tasks.com',
                        [task.assigned_to.email],
                        fail_silently=False,
                    )
                    count += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Email envoyé à {task.assigned_to.email} pour "{task.title}"'
                        )
                    )
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'✗ Erreur pour {task.assigned_to.email}: {str(e)}')
                    )

            # Aussi notifier le créateur du projet si différent
            if (task.project.creator and 
                task.project.creator.email and 
                task.project.creator != task.assigned_to):
                subject = f'📋 Rappel projet: {task.title} approche ({task.assigned_to.get_full_name()})'
                message = self._build_project_creator_message(task, days_before)
                
                try:
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL or 'noreply@esmt-tasks.com',
                        [task.project.creator.email],
                        fail_silently=False,
                    )
                    count += 1
                except Exception:
                    pass

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✓ {count} notification(s) email envoyée(s) avec succès!'
            )
        )

    def _build_email_message(self, task, days_before):
        """Construire le message email pour l'utilisateur assigné"""
        deadline_str = task.deadline.strftime('%d/%m/%Y')
        
        return f"""
Bonjour {task.assigned_to.get_full_name() or task.assigned_to.username},

Rappel: La tâche suivante arrive à sa date limite dans {days_before} jour(s):

📌 TÂCHE: {task.title}
📅 DEADLINE: {deadline_str}
📊 STATUT: {task.get_status_display()}
📂 PROJET: {task.project.name}

Description:
{task.description or '(Pas de description)'}

Accédez à votre tableau de bord pour mettre à jour le statut de cette tâche.

---
Application ESMT - Gestion Collaborative de Tâches
Cet email a été envoyé automatiquement. Veuillez ne pas y répondre.
"""

    def _build_project_creator_message(self, task, days_before):
        """Construire le message email pour le créateur du projet"""
        deadline_str = task.deadline.strftime('%d/%m/%Y')
        
        return f"""
Bonjour {task.project.creator.get_full_name() or task.project.creator.username},

Votre projet "{task.project.name}" a une tâche qui arrive à sa deadline dans {days_before} jour(s):

📌 TÂCHE: {task.title}
👤 ASSIGNÉ À: {task.assigned_to.get_full_name() or task.assigned_to.username}
📅 DEADLINE: {deadline_str}
📊 STATUT: {task.get_status_display()}

Veuillez vérifier la progression de cette tâche.

---
Application ESMT - Gestion Collaborative de Tâches
"""
