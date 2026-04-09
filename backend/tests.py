from datetime import date, timedelta
from uuid import uuid4

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Profile, Project, Task
from .views import calculate_developer_stats


class ProjectDeleteTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager_username = f'test_manager_owner_{suffix}'
        self.other_manager_username = f'test_manager_other_{suffix}'
        self.developer_username = f'test_developer_worker_{suffix}'
        self.manager = User.objects.create_user(username=self.manager_username, password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.other_manager = User.objects.create_user(username=self.other_manager_username, password='secret123')
        Profile.objects.create(
            user=self.other_manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=self.developer_username, password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='CRM Platforma',
            description='Test loyiha',
            manager=self.manager,
        )
        Task.objects.create(
            project=self.project,
            title='Auth moduli',
            description='Task desc',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=3),
        )

    def test_manager_can_delete_own_project(self):
        self.client.login(username=self.manager_username, password='secret123')
        response = self.client.post(reverse('project_delete', args=[self.project.id]))

        self.assertRedirects(response, reverse('dashboard'))
        self.assertFalse(Project.objects.filter(id=self.project.id).exists())
        self.assertFalse(Task.objects.filter(project=self.project).exists())

    def test_other_manager_cannot_delete_project(self):
        self.client.login(username=self.other_manager_username, password='secret123')
        response = self.client.post(reverse('project_delete', args=[self.project.id]))

        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(Project.objects.filter(id=self.project.id).exists())


class ProjectProgressTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'project_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'project_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='Analytics Core',
            description='Progress test loyiha',
            manager=self.manager,
        )

    def test_project_progress_recalculates_when_new_task_is_added(self):
        Task.objects.create(
            project=self.project,
            title='Task 1',
            description='done task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_DONE,
        )
        Task.objects.create(
            project=self.project,
            title='Task 2',
            description='done task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_DONE,
        )
        Task.objects.create(
            project=self.project,
            title='Task 3',
            description='done task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_DONE,
        )

        self.assertEqual(self.project.progress_percent(), 100)

        Task.objects.create(
            project=self.project,
            title='Task 4',
            description='new task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=4),
            status=Task.STATUS_TODO,
        )

        self.assertEqual(self.project.progress_percent(), 75)

    def test_developer_project_completion_uses_only_that_project_tasks(self):
        other_project = Project.objects.create(
            name='Mobile App',
            description='Boshqa loyiha',
            manager=self.manager,
        )
        Task.objects.create(
            project=self.project,
            title='Current project done',
            description='done task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_DONE,
        )
        Task.objects.create(
            project=self.project,
            title='Current project todo',
            description='todo task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=5),
            status=Task.STATUS_TODO,
        )
        Task.objects.create(
            project=other_project,
            title='Other project todo',
            description='other task',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=7),
            status=Task.STATUS_TODO,
        )

        stats = calculate_developer_stats(
            self.developer,
            tasks=self.developer.tasks.filter(project=self.project),
        )

        self.assertEqual(stats['total'], 2)
        self.assertEqual(stats['done'], 1)
        self.assertEqual(stats['completion_percent'], 50)


class TaskCreateFixedProjectTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'task_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'task_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='CRM Platforma',
            description='Main project',
            manager=self.manager,
        )
        self.other_project = Project.objects.create(
            name='Mobil Ilova',
            description='Other project',
            manager=self.manager,
        )

    def test_task_form_shows_fixed_project_as_readonly_when_opened_from_project(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('task_create') + f'?project={self.project.id}')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Loyiha avtomatik tanlandi va o'zgartirilmaydi.")
        self.assertContains(response, f'value="{self.project.name}"')

    def test_post_uses_project_from_query_even_if_project_field_is_tampered(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.post(
            reverse('task_create') + f'?project={self.project.id}',
            {
                'project': self.other_project.id,
                'title': 'API endpoint',
                'description': 'Build endpoint',
                'assigned_to': self.developer.id,
                'start_date': date.today(),
                'deadline': date.today() + timedelta(days=3),
                'priority': Task.PRIORITY_MEDIUM,
            },
        )

        created_task = Task.objects.get(title='API endpoint')
        self.assertRedirects(response, reverse('project_detail', args=[self.project.id]))
        self.assertEqual(created_task.project, self.project)

    def test_task_create_without_project_redirects_to_dashboard(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('task_create'))

        self.assertRedirects(response, reverse('dashboard'))


class ProfileEditPermissionTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'perm_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'perm_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )

    def test_manager_cannot_edit_developer_profile(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('profile_edit', args=[self.developer.id]))

        self.assertRedirects(response, reverse('dashboard'))

    def test_developer_can_edit_own_profile(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('profile_edit', args=[self.developer.id]))

        self.assertEqual(response.status_code, 200)


class TaskApprovalFlowTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'approval_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'approval_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='Approval Project',
            description='Approval flow',
            manager=self.manager,
        )
        self.task = Task.objects.create(
            project=self.project,
            title='Submit API',
            description='Need manager approval',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_IN_PROGRESS,
            progress=80,
        )

    def test_developer_done_submission_stays_in_progress_until_manager_approves(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.post(
            reverse('task_detail', args=[self.task.id]),
            {
                'status': Task.STATUS_DONE,
                'developer_comment': 'Ready for review',
            },
        )

        self.assertRedirects(response, reverse('task_detail', args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.STATUS_IN_PROGRESS)
        self.assertTrue(self.task.completion_requested)

    def test_manager_approval_marks_task_done(self):
        self.task.completion_requested = True
        self.task.status = Task.STATUS_IN_PROGRESS
        self.task.save()
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.post(
            reverse('task_detail', args=[self.task.id]),
            {'action': 'approve_completion'},
        )

        self.assertRedirects(response, reverse('task_detail', args=[self.task.id]))
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.STATUS_DONE)
        self.assertFalse(self.task.completion_requested)


class LanguageSwitchTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'lang_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'lang_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='CRM Platforma',
            description='Lang project',
            manager=self.manager,
        )
        self.task = Task.objects.create(
            project=self.project,
            title='Auth testlari',
            description='Lang deadline',
            assigned_to=self.developer,
            start_date=date.today() - timedelta(days=3),
            deadline=date.today() - timedelta(days=1),
            status=Task.STATUS_IN_PROGRESS,
        )

    def test_manager_shell_translates_after_language_switch(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.post(
            reverse('set_language'),
            {'language': 'ru', 'next': reverse('manager_deadlines')},
            follow=True,
        )

        self.assertEqual(self.client.session.get('site_language'), 'ru')
        self.assertContains(response, 'Основное')
        self.assertContains(response, 'Оповещения по дедлайнам')
        self.assertContains(response, 'Профиль менеджера')

    def test_uzbek_translation_applies_to_english_source_strings(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.post(
            reverse('set_language'),
            {'language': 'uz', 'next': reverse('manager_deadlines')},
            follow=True,
        )

        self.assertContains(response, 'Project boshqaruvi markazi')
        self.assertContains(response, "Kechikayotgan vazifalar shu yerda alohida bo'lim bo'lib ko'rsatiladi.")

    def test_english_translation_applies_to_dynamic_deadline_labels(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.post(
            reverse('set_language'),
            {'language': 'en', 'next': reverse('manager_deadlines')},
            follow=True,
        )

        self.assertContains(response, '1 days overdue')


class DeveloperVisibilityTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'visibility_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.developer = User.objects.create_user(username=f'visibility_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        self.project = Project.objects.create(
            name='Private Manager Project',
            description='Visibility test',
            manager=self.manager,
        )
        self.task = Task.objects.create(
            project=self.project,
            title='Assigned task',
            description='Assigned to developer',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=2),
            status=Task.STATUS_IN_PROGRESS,
        )

    def test_developer_cannot_see_manager_projects_section(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('manager_profile', args=[self.manager.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Manager loyihalari')
        self.assertNotContains(response, 'project/1')

    def test_removed_developer_today_route_is_not_available(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get('/developer/today/')

        self.assertEqual(response.status_code, 404)

    def test_developer_profile_does_not_show_remove_button_to_developer(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('developer_profile', args=[self.developer.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Jamoadan chiqarish')

    def test_developer_dashboard_shows_only_nearest_unfinished_tasks(self):
        self.client.login(username=self.developer.username, password='secret123')

        completed_task = Task.objects.create(
            project=self.project,
            title='Completed task',
            description='done',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=1),
            status=Task.STATUS_DONE,
        )
        near_task = Task.objects.create(
            project=self.project,
            title='Near task',
            description='near',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=1),
            status=Task.STATUS_TODO,
        )
        far_task = Task.objects.create(
            project=self.project,
            title='Far task',
            description='far',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=6),
            status=Task.STATUS_TODO,
        )
        extra_task = Task.objects.create(
            project=self.project,
            title='Extra task',
            description='extra',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=10),
            status=Task.STATUS_TODO,
        )

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '$ developer --tasks')
        self.assertContains(response, 'Assigned task')
        self.assertContains(response, 'Near task')
        self.assertNotContains(response, 'Completed task')
        self.assertContains(response, 'Vazifani ochish', count=2)

    def test_developer_project_detail_hides_task_table(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('project_detail', args=[self.project.id]))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, '<table class="table align-middle">', html=True)

    def test_developer_tasks_page_shows_only_unfinished_tasks(self):
        self.client.login(username=self.developer.username, password='secret123')
        done_task = Task.objects.create(
            project=self.project,
            title='Done task',
            description='done',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=1),
            status=Task.STATUS_DONE,
        )

        response = self.client.get(reverse('developer_tasks'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Assigned task')
        self.assertNotContains(response, 'Done task')

    def test_developer_completed_page_shows_only_done_tasks(self):
        self.client.login(username=self.developer.username, password='secret123')
        Task.objects.create(
            project=self.project,
            title='Done task',
            description='done',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=1),
            status=Task.STATUS_DONE,
        )

        response = self.client.get(reverse('developer_completed'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Done task')
        self.assertContains(response, '$ developer --completed')
        self.assertContains(response, 'Bajarildi')


class ProjectSectionTests(TestCase):
    def setUp(self):
        suffix = uuid4().hex[:8]
        self.manager = User.objects.create_user(username=f'projects_manager_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.manager,
            role=Profile.ROLE_MANAGER,
            specialization=Profile.SPECIALIZATION_OTHER,
        )
        self.projects = []
        for index in range(4):
            self.projects.append(Project.objects.create(
                name=f'Project {index + 1}',
                description='Preview test',
                manager=self.manager,
            ))
        self.developer = User.objects.create_user(username=f'projects_dev_{suffix}', password='secret123')
        Profile.objects.create(
            user=self.developer,
            role=Profile.ROLE_DEVELOPER,
            specialization=Profile.SPECIALIZATION_BACKEND,
        )
        Task.objects.create(
            project=self.projects[3],
            title='Completed project task',
            description='done',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=1),
            status=Task.STATUS_DONE,
        )
        Task.objects.create(
            project=self.projects[1],
            title='Active project task',
            description='in progress',
            assigned_to=self.developer,
            start_date=date.today(),
            deadline=date.today() + timedelta(days=3),
            status=Task.STATUS_IN_PROGRESS,
        )

    def test_manager_dashboard_shows_only_latest_three_projects(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Project 4')
        self.assertContains(response, 'Project 3')
        self.assertContains(response, 'Project 2')
        self.assertContains(response, 'Project 1')
        self.assertContains(response, '$ manager --dashboard')

    def test_manager_completed_page_shows_only_completed_projects(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('manager_completed'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Project 4')
        self.assertContains(response, '$ manager --completed')
        self.assertNotContains(response, 'Project 1')

    def test_manager_projects_page_shows_all_projects(self):
        self.client.login(username=self.manager.username, password='secret123')

        response = self.client.get(reverse('manager_projects'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Project 3')
        self.assertContains(response, 'Project 2')
        self.assertContains(response, 'Project 1')
        self.assertNotContains(response, 'Project 4')

    def test_developer_projects_page_shows_only_unfinished_projects(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('developer_projects'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'src/projects/{self.projects[1].id}')
        self.assertNotContains(response, f'src/projects/{self.projects[3].id}')

    def test_developer_completed_projects_page_shows_only_completed_projects(self):
        self.client.login(username=self.developer.username, password='secret123')

        response = self.client.get(reverse('developer_completed_projects'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'src/projects/{self.projects[3].id}')
        self.assertContains(response, '$ developer --completed-projects')
        self.assertNotContains(response, f'src/projects/{self.projects[1].id}')
