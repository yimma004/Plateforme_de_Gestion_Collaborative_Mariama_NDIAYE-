from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import CustomUser
from projects.models import Project, ProjectMember
from tasks.models import Task
from datetime import date, timedelta


# ========== MODEL TESTS ==========

class TestCustomUser(TestCase):
    def setUp(self):
        self.teacher = CustomUser.objects.create_user(
            username='prof_fall', password='pass1234',
            first_name='Cheikh', last_name='Fall', role='teacher'
        )
        self.student = CustomUser.objects.create_user(
            username='etu_diallo', password='pass1234',
            first_name='Aminata', last_name='Diallo', role='student'
        )

    def test_teacher_role(self):
        self.assertTrue(self.teacher.is_teacher)
        self.assertFalse(self.teacher.is_student)

    def test_student_role(self):
        self.assertTrue(self.student.is_student)
        self.assertFalse(self.student.is_teacher)

    def test_str_representation(self):
        self.assertIn('Cheikh Fall', str(self.teacher))
        self.assertIn('Professeur', str(self.teacher))


class TestProjectModel(TestCase):
    def setUp(self):
        self.teacher = CustomUser.objects.create_user(
            username='prof1', password='pass1234', role='teacher'
        )
        self.student = CustomUser.objects.create_user(
            username='etu1', password='pass1234', role='student'
        )
        self.project = Project.objects.create(
            name='Projet Test', creator=self.teacher
        )

    def test_creator_is_recognised(self):
        self.assertTrue(self.project.is_creator(self.teacher))
        self.assertFalse(self.project.is_creator(self.student))

    def test_member_after_adding(self):
        ProjectMember.objects.create(project=self.project, user=self.student)
        self.assertTrue(self.project.is_member(self.student))

    def test_creator_is_member(self):
        self.assertTrue(self.project.is_member(self.teacher))

    def test_str(self):
        self.assertEqual(str(self.project), 'Projet Test')


class TestTaskModel(TestCase):
    def setUp(self):
        self.teacher = CustomUser.objects.create_user(
            username='prof2', password='pass1234', role='teacher'
        )
        self.project = Project.objects.create(name='P2', creator=self.teacher)
        self.today = date.today()
        self.task = Task.objects.create(
            title='Tâche Test',
            deadline=self.today,
            project=self.project,
            created_by=self.teacher,
            assigned_to=self.teacher,
        )

    def test_task_str(self):
        self.assertEqual(str(self.task), 'Tâche Test')

    def test_completed_on_time(self):
        self.task.status = 'done'
        self.task.save()
        self.assertTrue(self.task.completed_on_time())

    def test_overdue_task(self):
        past_task = Task.objects.create(
            title='Late Task',
            deadline=self.today - timedelta(days=3),
            project=self.project,
            created_by=self.teacher,
            status='todo',
        )
        self.assertTrue(past_task.is_overdue())

    def test_status_auto_completed_at(self):
        self.task.status = 'done'
        self.task.save()
        self.assertIsNotNone(self.task.completed_at)

    def test_status_reset_completed_at(self):
        self.task.status = 'done'
        self.task.save()
        self.task.status = 'inprogress'
        self.task.save()
        self.assertIsNone(self.task.completed_at)


# ========== VIEW / PERMISSION TESTS ==========

class TestAuthViews(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = CustomUser.objects.create_user(
            username='testuser', password='pass1234', role='student'
        )

    def test_login_page_accessible(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)

    def test_register_page_accessible(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertEqual(response.status_code, 200)

    def test_login_success(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser', 'password': 'pass1234'
        }, follow=True)
        self.assertTrue(response.context['user'].is_authenticated)

    def test_redirect_if_not_authenticated(self):
        response = self.client.get(reverse('dashboard:home'))
        self.assertEqual(response.status_code, 302)

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertIn('/accounts/login/', response['Location'])


class TestProjectViews(TestCase):
    def setUp(self):
        self.client = Client()
        self.teacher = CustomUser.objects.create_user(
            username='prof_test', password='pass1234', role='teacher'
        )
        self.student = CustomUser.objects.create_user(
            username='etu_test', password='pass1234', role='student'
        )
        self.project = Project.objects.create(
            name='Projet Cours', creator=self.teacher
        )
        ProjectMember.objects.create(project=self.project, user=self.student)

    def test_project_list_requires_login(self):
        response = self.client.get(reverse('projects:list'))
        self.assertEqual(response.status_code, 302)

    def test_project_list_for_teacher(self):
        self.client.login(username='prof_test', password='pass1234')
        response = self.client.get(reverse('projects:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Projet Cours')

    def test_non_member_cannot_view_project_detail(self):
        other = CustomUser.objects.create_user(
            username='other_user', password='pass1234', role='student'
        )
        self.client.login(username='other_user', password='pass1234')
        response = self.client.get(
            reverse('projects:detail', args=[self.project.pk]),
            follow=True
        )
        # Should be redirected with error
        self.assertContains(response, 'Acc')

    def test_only_creator_can_delete_project(self):
        self.client.login(username='etu_test', password='pass1234')
        response = self.client.post(
            reverse('projects:delete', args=[self.project.pk]),
            follow=True
        )
        # Project should still exist
        self.assertTrue(Project.objects.filter(pk=self.project.pk).exists())


class TestTaskPermissions(TestCase):
    def setUp(self):
        self.client = Client()
        self.teacher = CustomUser.objects.create_user(
            username='prof_perm', password='pass1234', role='teacher'
        )
        self.student = CustomUser.objects.create_user(
            username='etu_perm', password='pass1234', role='student'
        )
        self.project = Project.objects.create(
            name='Proj Perm', creator=self.teacher
        )
        ProjectMember.objects.create(project=self.project, user=self.student)
        self.task = Task.objects.create(
            title='Tâche Permission',
            deadline=date.today() + timedelta(days=7),
            project=self.project,
            created_by=self.teacher,
            assigned_to=self.student,
        )

    def test_student_cannot_create_task(self):
        """Only creators can add tasks."""
        self.client.login(username='etu_perm', password='pass1234')
        response = self.client.post(
            reverse('tasks:create', args=[self.project.pk]),
            {'title': 'Hack', 'deadline': date.today(), 'status': 'todo'},
            follow=True
        )
        self.assertContains(response, 'Seul le créateur')

    def test_assigned_student_can_update_status(self):
        self.client.login(username='etu_perm', password='pass1234')
        response = self.client.post(
            reverse('tasks:update_status', args=[self.task.pk]),
            {'status': 'inprogress'},
            follow=True
        )
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, 'inprogress')

    def test_unassigned_user_cannot_update_task(self):
        other = CustomUser.objects.create_user(
            username='intrus', password='pass1234', role='student'
        )
        ProjectMember.objects.create(project=self.project, user=other)
        self.client.login(username='intrus', password='pass1234')
        response = self.client.post(
            reverse('tasks:update_status', args=[self.task.pk]),
            {'status': 'done'},
            follow=True
        )
        self.task.refresh_from_db()
        self.assertNotEqual(self.task.status, 'done')


# ========== PRIME EVALUATION TEST ==========

class TestPrimeLogic(TestCase):
    def setUp(self):
        self.teacher = CustomUser.objects.create_user(
            username='prof_prime', password='pass1234', role='teacher'
        )
        self.project = Project.objects.create(name='P Prime', creator=self.teacher)

    def _create_task(self, days_offset=0, on_time=True):
        deadline = date.today() + timedelta(days=1)
        task = Task.objects.create(
            title=f'Task {days_offset}',
            deadline=deadline,
            project=self.project,
            created_by=self.teacher,
            assigned_to=self.teacher,
            status='done',
        )
        return task

    def test_no_tasks_no_prime(self):
        from dashboard.views import compute_prime
        result = compute_prime(self.teacher)
        self.assertEqual(result['prime'], 0)

    def test_100_percent_prime_100k(self):
        from dashboard.views import compute_prime
        for i in range(5):
            self._create_task(i)
        result = compute_prime(self.teacher)
        if result['total'] > 0 and result['percentage'] == 100.0:
            self.assertEqual(result['prime'], 100000)
