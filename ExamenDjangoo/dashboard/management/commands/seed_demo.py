from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import CustomUser
from projects.models import Project, ProjectMember
from tasks.models import Task


class Command(BaseCommand):
    help = "Cree des donnees de demo: professeurs, etudiants, projets et taches."

    @transaction.atomic
    def handle(self, *args, **options):
        users = self._create_users()
        projects = self._create_projects(users)
        self._create_tasks(users, projects)
        self.stdout.write(self.style.SUCCESS("Seed demo termine avec succes."))
        self.stdout.write("Comptes (mot de passe: Demo12345!):")
        for username in ["prof.ndiaye", "prof.ba", "etu.mariama", "etu.ousmane", "etu.awa"]:
            self.stdout.write(f"- {username}")

    def _create_users(self):
        raw_users = [
            {
                "username": "prof.ndiaye",
                "first_name": "Cheikh",
                "last_name": "Ndiaye",
                "email": "cheikh.ndiaye@esmt.sn",
                "role": "teacher",
            },
            {
                "username": "prof.ba",
                "first_name": "Fatou",
                "last_name": "Ba",
                "email": "fatou.ba@esmt.sn",
                "role": "teacher",
            },
            {
                "username": "etu.mariama",
                "first_name": "Mariama",
                "last_name": "Ndiaye",
                "email": "mariama.ndiaye@esmt.sn",
                "role": "student",
            },
            {
                "username": "etu.ousmane",
                "first_name": "Ousmane",
                "last_name": "Diallo",
                "email": "ousmane.diallo@esmt.sn",
                "role": "student",
            },
            {
                "username": "etu.awa",
                "first_name": "Awa",
                "last_name": "Fall",
                "email": "awa.fall@esmt.sn",
                "role": "student",
            },
        ]
        out = {}
        for data in raw_users:
            user, created = CustomUser.objects.get_or_create(
                username=data["username"],
                defaults={
                    "first_name": data["first_name"],
                    "last_name": data["last_name"],
                    "email": data["email"],
                    "role": data["role"],
                },
            )
            if not created:
                user.first_name = data["first_name"]
                user.last_name = data["last_name"]
                user.email = data["email"]
                user.role = data["role"]
            user.set_password("Demo12345!")
            user.save()
            out[data["username"]] = user
        return out

    def _create_projects(self, users):
        raw_projects = [
            {
                "name": "Plateforme de Co-voiturage ESMT",
                "description": "Application pour relier etudiants conducteurs et passagers selon les zones de Dakar.",
                "creator": "etu.mariama",
                "members": ["etu.ousmane", "etu.awa", "prof.ndiaye"],
            },
            {
                "name": "Optimisation du Reseau Wi-Fi du Campus",
                "description": "Audit couverture, recommandations et plan de deploiement.",
                "creator": "prof.ndiaye",
                "members": ["etu.mariama", "etu.ousmane", "prof.ba"],
            },
            {
                "name": "Suivi Pedagogique Intelligent",
                "description": "Dashboard de suivi des modules, absences et performances.",
                "creator": "prof.ba",
                "members": ["etu.awa", "etu.mariama", "prof.ndiaye"],
            },
        ]
        out = {}
        for data in raw_projects:
            creator = users[data["creator"]]
            project, _ = Project.objects.get_or_create(
                name=data["name"],
                creator=creator,
                defaults={"description": data["description"]},
            )
            project.description = data["description"]
            project.save()

            for username in data["members"]:
                member = users[username]
                ProjectMember.objects.get_or_create(project=project, user=member)
            out[data["name"]] = project
        return out

    def _create_tasks(self, users, projects):
        today = date.today()
        raw_tasks = [
            {
                "project": "Plateforme de Co-voiturage ESMT",
                "title": "Conception du schema de base de donnees",
                "description": "Definir les tables utilisateurs, trajets, reservations et notifications.",
                "status": "todo",
                "deadline": today + timedelta(days=9),
                "assigned_to": "etu.mariama",
                "created_by": "etu.mariama",
            },
            {
                "project": "Plateforme de Co-voiturage ESMT",
                "title": "Prototype ecran de recherche de trajet",
                "description": "Maquette et integration HTML/CSS avec filtres zone et horaire.",
                "status": "inprogress",
                "deadline": today + timedelta(days=4),
                "assigned_to": "etu.ousmane",
                "created_by": "etu.mariama",
            },
            {
                "project": "Optimisation du Reseau Wi-Fi du Campus",
                "title": "Cartographie des points morts",
                "description": "Mesurer le signal dans les batiments pedagogiques et administratifs.",
                "status": "done",
                "deadline": today - timedelta(days=2),
                "assigned_to": "etu.awa",
                "created_by": "prof.ndiaye",
            },
            {
                "project": "Optimisation du Reseau Wi-Fi du Campus",
                "title": "Plan de deploiement nouveaux AP",
                "description": "Proposer une architecture cible avec cout estimatif et planning.",
                "status": "inprogress",
                "deadline": today + timedelta(days=12),
                "assigned_to": "prof.ba",
                "created_by": "prof.ndiaye",
            },
            {
                "project": "Suivi Pedagogique Intelligent",
                "title": "API statistiques trimestrielles",
                "description": "Expose les indicateurs et taux d'achevement par trimestre.",
                "status": "done",
                "deadline": today - timedelta(days=5),
                "assigned_to": "prof.ndiaye",
                "created_by": "prof.ba",
            },
            {
                "project": "Suivi Pedagogique Intelligent",
                "title": "Tableau de bord etudiant",
                "description": "Vue des devoirs, deadlines et progression modules.",
                "status": "todo",
                "deadline": today + timedelta(days=15),
                "assigned_to": "etu.mariama",
                "created_by": "prof.ba",
            },
            {
                "project": "Suivi Pedagogique Intelligent",
                "title": "Mecanisme d'alerte deadlines",
                "description": "Notification cloche + email pour taches proches de l'echeance.",
                "status": "todo",
                "deadline": today + timedelta(days=6),
                "assigned_to": "etu.awa",
                "created_by": "prof.ba",
            },
        ]

        for item in raw_tasks:
            project = projects[item["project"]]
            assigned_to = users[item["assigned_to"]]
            created_by = users[item["created_by"]]
            task, created = Task.objects.get_or_create(
                project=project,
                title=item["title"],
                defaults={
                    "description": item["description"],
                    "deadline": item["deadline"],
                    "status": item["status"],
                    "assigned_to": assigned_to,
                    "created_by": created_by,
                },
            )
            if not created:
                task.description = item["description"]
                task.deadline = item["deadline"]
                task.status = item["status"]
                task.assigned_to = assigned_to
                task.created_by = created_by
                task.save()

            if item["status"] == "done":
                task.completed_at = timezone.now() - timedelta(days=1)
                task.save(update_fields=["completed_at", "updated_at"])
