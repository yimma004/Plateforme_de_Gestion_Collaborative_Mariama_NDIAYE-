# ESMT

Application web de gestion collaborative de projets et de taches pour **Etudiants** et **Professeurs** (ESMT).

## 1. Fonctionnalites principales

- Inscription, connexion, deconnexion
- Gestion du profil (nom, email, avatar, mot de passe)
- Gestion des projets (creer, modifier, supprimer)
- Gestion des taches (titre, description, date limite, statut, assignation)
- Tableau de bord avec filtres (statut, projet, utilisateur)
- Statistiques trimestrielles et annuelles
- Evaluation des primes enseignants:
  - `30 000 FCFA` si au moins `90%` des taches sont terminees dans les delais
  - `100 000 FCFA` si `100%` des taches sont terminees dans les delais
- API REST avec JWT

## 2. Stack technique

- Backend: Django
- API: Django REST Framework
- Auth API: JWT (`djangorestframework-simplejwt`)
- CORS: `django-cors-headers`
- Base de donnees: SQLite (par defaut)
- Tests: Django TestCase (compatibles `pytest-django`)

## 3. Installation et execution

### Prerequis

- Python 3.12+ (ou version equivalente)

### Etapes

```bash
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
py manage.py migrate
py manage.py seed_demo
py manage.py runserver
```

Application disponible sur:

- `http://127.0.0.1:8000/`

## 4. Comptes de demonstration

Mot de passe commun: `Demo12345!`

- `prof.ndiaye`
- `prof.ba`
- `etu.mariama`
- `etu.ousmane`
- `etu.awa`

Commande de rechargement des donnees de demo:

```bash
py manage.py seed_demo
```

## 5. Structure des applications

- `accounts`: utilisateurs, roles, authentification, profil
- `projects`: projets, membres de projet
- `tasks`: taches, statuts, assignation
- `dashboard`: tableau de bord, statistiques, primes

## 6. Modeles de donnees

### `CustomUser` (`accounts.models`)

- `username`, `first_name`, `last_name`, `email`
- `role` (`student` ou `teacher`)
- `avatar`, `bio`

### `Project` (`projects.models`)

- `name`, `description`
- `creator` (FK vers `CustomUser`)
- `members` (M2M via `ProjectMember`)

### `ProjectMember` (`projects.models`)

- `project` (FK)
- `user` (FK)
- `joined_at`

### `Task` (`tasks.models`)

- `title`, `description`
- `deadline`
- `status` (`todo`, `inprogress`, `done`)
- `project` (FK)
- `assigned_to` (FK nullable vers `CustomUser`)
- `created_by` (FK vers `CustomUser`)
- `completed_at`

## 7. Regles metier et permissions

- Seul le **createur** d'un projet peut:
  - creer/supprimer des taches
  - ajouter/supprimer des membres du projet
- Un utilisateur assigne a une tache peut mettre a jour son statut
- Un etudiant ne peut pas assigner une tache a un professeur
- Les utilisateurs non membres d'un projet ne peuvent pas acceder au detail du projet

## 8. Routes web principales

- `GET /accounts/register/`
- `GET /accounts/login/`
- `GET /accounts/profile/`
- `GET /dashboard/`
- `GET /dashboard/statistics/`
- `GET /dashboard/prime/`
- `GET /projects/`
- `GET /projects/<id>/`
- `GET /tasks/project/<project_id>/new/`

## 9. API REST (JWT)

Base: `/api/`

### Auth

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

## 10. Exemple rapide JWT

### Obtenir un token

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"prof.ndiaye\",\"password\":\"Demo12345!\"}"
```

### Appeler une route protegee

```bash
curl -X GET http://127.0.0.1:8000/api/projects/ ^
  -H "Authorization: Bearer VOTRE_ACCESS_TOKEN"
```

## 11. Tests

Lancer la suite:

```bash
py manage.py test
```

## 12. Livrables

- Code source complet
- Documentation (README + rapport)
- Demonstration fonctionnelle


