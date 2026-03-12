# Rapport de Projet
## Application de Gestion des Taches Collaboratives - ESMT

## 1. Introduction

Ce projet consiste a developper une application web de gestion collaborative des projets et des taches, destinee aux enseignants et etudiants de l'ESMT.

L'objectif est de permettre:

- la creation de projets collaboratifs
- l'assignation et le suivi des taches
- l'analyse statistique trimestrielle et annuelle
- l'evaluation des primes des enseignants selon des regles precises

## 2. Contexte et objectifs du cahier des charges

Le cahier des charges impose:

- deux profils utilisateur (`Etudiant` et `Professeur`)
- gestion des utilisateurs (inscription, connexion, profil)
- gestion des projets (CRUD)
- gestion des taches (CRUD + statuts)
- regles de permissions strictes
- tableau de bord avec filtres
- statistiques trimestrielles et annuelles
- evaluation des primes:
  - `30 000 FCFA` si au moins `90%` des taches sont terminees dans les delais
  - `100 000 FCFA` si `100%` des taches sont terminees dans les delais

## 3. Choix techniques

- Framework backend: **Django**
- API: **Django REST Framework**
- Authentification API: **JWT (SimpleJWT)**
- ORM: **Django ORM**
- Gestion CORS: **django-cors-headers**
- Base de donnees: **SQLite** (version simplifiee du projet)
- Frontend objectif 1: **Django Templates** (HTML/CSS/JS)

## 4. Architecture du projet

Le projet est organise en 4 applications principales:

- `accounts`:
  - gestion des utilisateurs, roles, profil
- `projects`:
  - gestion des projets et membres
- `tasks`:
  - gestion des taches et statuts
- `dashboard`:
  - tableau de bord, statistiques et evaluation de primes

## 5. Modeles de donnees

### 5.1 Utilisateur (`CustomUser`)

Champs principaux:

- `username`, `first_name`, `last_name`, `email`
- `role` (`student`/`teacher`)
- `avatar`, `bio`

### 5.2 Projet (`Project`)

Champs principaux:

- `name`, `description`
- `creator` (FK utilisateur)
- `members` (M2M via table intermediaire)

### 5.3 Membre de projet (`ProjectMember`)

- `project` (FK)
- `user` (FK)
- `joined_at`

### 5.4 Tache (`Task`)

Champs principaux:

- `title`, `description`
- `deadline`
- `status` (`todo`, `inprogress`, `done`)
- `project` (FK)
- `assigned_to` (FK utilisateur)
- `created_by` (FK utilisateur)
- `completed_at`

## 6. Fonctionnalites implementees

### 6.1 Gestion des utilisateurs

- inscription et connexion
- deconnexion
- mise a jour du profil (nom, email, avatar, mot de passe)

### 6.2 Gestion des projets

- creation, modification, suppression
- detail d'un projet avec liste de taches
- ajout/suppression de membres (par le createur uniquement)

### 6.3 Gestion des taches

- creation d'une tache dans un projet
- modification/suppression de tache
- mise a jour du statut
- assignation a un membre du projet

### 6.4 Permissions et roles

- seuls les createurs de projet peuvent ajouter/supprimer taches et membres
- un membre assigne peut uniquement modifier le statut de sa tache
- un etudiant ne peut pas assigner de tache a un professeur

### 6.5 Dashboard, stats et primes

- dashboard avec filtres (statut, projet, utilisateur)
- statistiques trimestrielles et annuelles
- evaluation des primes des enseignants avec affichage du budget total

## 7. API REST exposee

Base API: `/api/`

### Authentification

- `POST /api/auth/register/`
- `POST /api/auth/token/`
- `POST /api/auth/token/refresh/`
- `GET /api/auth/me/`

### Utilisateurs

- `GET /api/users/?role=teacher|student`

### Projets

- `GET /api/projects/`
- `POST /api/projects/`
- `GET /api/projects/<id>/`
- `PUT/PATCH /api/projects/<id>/`
- `DELETE /api/projects/<id>/`

### Taches

- `GET /api/tasks/`
- `POST /api/tasks/`
- `GET /api/tasks/<id>/`
- `PUT/PATCH /api/tasks/<id>/`
- `DELETE /api/tasks/<id>/`

### Statistiques

- `GET /api/statistics/?year=2026`

## 8. Installation et execution

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Acces application:

- `http://127.0.0.1:8000/`

## 9. Comptes de demonstration

Mot de passe commun:

- `Demo12345!`

Utilisateurs:

- `prof.ndiaye`
- `prof.ba`
- `etu.mariama`
- `etu.ousmane`
- `etu.awa`

## 10. Tests

Commande:

```bash
py manage.py test
```

Resultat actuel:

- 26 tests executes avec succes

## 11. Demonstration fonctionnelle (plan de presentation)

1. Connexion avec un compte Professeur
2. Affichage du dashboard et des filtres
3. Consultation d'un projet, creation/modification de taches
4. Verification des permissions avec un compte Etudiant
5. Consultation des statistiques trimestrielles/annuelles
6. Consultation de la page d'evaluation des primes
7. Exemple rapide d'appel API JWT

## 12. Conclusion

Le projet couvre les fonctionnalites principales demandees dans le cahier des charges:

- gestion utilisateurs/projets/taches
- gestion des roles et permissions
- statistiques et evaluation des primes
- API REST securisee par JWT
- tests de validation

Le livrable est pret pour la soumission avec code source, documentation technique et demonstration fonctionnelle.


