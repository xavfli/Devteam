from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from backend.models import Profile, Project, Task


class Command(BaseCommand):
    """Demo foydalanuvchilar, loyihalar va vazifalarni bazaga yozadi."""

    help = 'Demo manager, developer, project va task maʼlumotlarini yaratadi.'

    def handle(self, *args, **options):
        """Command ishga tushganda barcha demo obyektlarni idempotent yaratadi."""
        today = timezone.localdate()

        admin_user = self.create_admin_user()
        manager = self.create_user('manager', 'manager123', 'Bosh', 'Mutaxassis', Profile.ROLE_MANAGER, '', 'team_manager', '+998 90 000 00 01')
        backend = self.create_user('backend', 'dev123', 'Backend', 'Developer', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_BACKEND, 'backend_dev', '+998 90 111 11 11')
        backend2 = self.create_user('backend2', 'dev123', 'Aziz', 'APIchi', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_BACKEND, 'aziz_backend', '+998 90 111 11 12')
        backend3 = self.create_user('backend3', 'dev123', 'Jasur', 'Serverchi', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_BACKEND, 'jasur_backend', '+998 90 111 11 13')
        frontend = self.create_user('frontend', 'dev123', 'Frontend', 'Developer', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_FRONTEND, 'frontend_dev', '+998 90 222 22 22')
        frontend2 = self.create_user('frontend2', 'dev123', 'Madina', 'UIchi', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_FRONTEND, 'madina_frontend', '+998 90 222 22 23')
        ai1 = self.create_user('ai1', 'dev123', 'Ali', 'AIchi', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_AI, 'ali_ai', '+998 90 444 44 41')
        ai2 = self.create_user('ai2', 'dev123', 'Zarina', 'MLchi', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_AI, 'zarina_ai', '+998 90 444 44 42')
        qa = self.create_user('qa', 'dev123', 'QA', 'Engineer', Profile.ROLE_DEVELOPER, Profile.SPECIALIZATION_OTHER, 'qa_engineer', '+998 90 333 33 33')

        crm, _ = Project.objects.get_or_create(
            name='CRM Platforma',
            manager=manager,
            defaults={'description': 'Mijozlar bilan ishlash jarayonlarini avtomatlashtirish.'},
        )
        mobile, _ = Project.objects.get_or_create(
            name='Mobil Ilova',
            manager=manager,
            defaults={'description': 'Jamoa task monitoringi uchun mobil interfeys.'},
        )

        self.create_task(crm, 'REST API yaratish', backend, today - timedelta(days=2), today + timedelta(days=5), 'high', 45)
        self.create_task(crm, 'Payment webhook yozish', backend2, today - timedelta(days=1), today + timedelta(days=1), 'high', 20)
        self.create_task(crm, 'Cache layer sozlash', backend3, today, today + timedelta(days=4), 'medium', 10)
        self.create_task(crm, 'Dashboard UI cardlari', frontend, today - timedelta(days=1), today + timedelta(days=3), 'medium', 60)
        self.create_task(crm, 'Developer profil UI', frontend2, today, today, 'high', 30)
        self.create_task(crm, 'Auth testlari', qa, today - timedelta(days=5), today - timedelta(days=1), 'high', 70)
        self.create_task(mobile, 'Push notification integratsiyasi', backend, today, today + timedelta(days=7), 'medium', 10)
        self.create_task(mobile, 'Responsive layout', frontend, today - timedelta(days=3), today + timedelta(days=2), 'low', 80)
        self.create_task(mobile, 'AI task recommendation modeli', ai1, today, today + timedelta(days=6), 'high', 15)
        self.create_task(mobile, 'Deadline risk scoring', ai2, today - timedelta(days=2), today, 'high', 55)

        self.stdout.write(self.style.SUCCESS('Demo data tayyor. Loginlar README.md ichida yozilgan.'))

    def create_admin_user(self):
        """Django admin panel uchun demo superuser yaratadi."""
        user, created = User.objects.get_or_create(username='admin')
        user.first_name = 'System'
        user.last_name = 'Admin'
        user.email = 'admin@example.com'
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.set_password('admin123')
        user.save()

        Profile.objects.update_or_create(
            user=user,
            defaults={
                'role': Profile.ROLE_MANAGER,
                'specialization': '',
                'telegram_username': 'system_admin',
                'phone_number': '+998 90 000 00 00',
            },
        )
        return user

    def create_user(self, username, password, first_name, last_name, role, specialization, telegram_username, phone_number):
        """Foydalanuvchi va uning profilini yaratadi yoki mavjudini yangilaydi."""
        user, created = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        if created:
            user.set_password(password)
        user.save()

        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = role
        profile.specialization = specialization
        profile.phone_number = phone_number
        profile.telegram_username = telegram_username
        profile.save()
        return user

    def create_task(self, project, title, assigned_to, start_date, deadline, priority, progress):
        """Bir xil nomli demo vazifa takrorlanmasligi uchun get_or_create ishlatadi."""
        Task.objects.get_or_create(
            project=project,
            title=title,
            defaults={
                'description': f'{title} bo‘yicha ishni bajarish va natijani tizimga yuklash.',
                'assigned_to': assigned_to,
                'start_date': start_date,
                'deadline': deadline,
                'priority': priority,
                'progress': progress,
                'status': Task.STATUS_IN_PROGRESS,
            },
        )
