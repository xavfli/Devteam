from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone

from .translations import translate_text


class Profile(models.Model):
    """Django User modeliga loyiha roli va mutaxassisligini qo'shib beradi."""

    ROLE_MANAGER = 'manager'
    ROLE_DEVELOPER = 'developer'
    ROLE_CHOICES = [
        (ROLE_MANAGER, 'Bosh mutaxassis'),
        (ROLE_DEVELOPER, 'Dasturchi'),
    ]

    SPECIALIZATION_BACKEND = 'backend'
    SPECIALIZATION_FRONTEND = 'frontend'
    SPECIALIZATION_AI = 'ai'
    SPECIALIZATION_OTHER = 'other'
    SPECIALIZATION_CHOICES = [
        (SPECIALIZATION_BACKEND, 'Backend developer'),
        (SPECIALIZATION_FRONTEND, 'Frontend developer'),
        (SPECIALIZATION_AI, 'Sunʼiy intellekt developer'),
        (SPECIALIZATION_OTHER, 'Boshqa'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    specialization = models.CharField(
        max_length=20,
        choices=SPECIALIZATION_CHOICES,
        blank=True,
        help_text='Faqat developerlar uchun kerak.',
    )
    telegram_username = models.CharField(
        max_length=80,
        blank=True,
        help_text='Masalan: username, @ belgisiz yoziladi.',
    )
    telegram_chat_id = models.CharField(
        max_length=80,
        blank=True,
        help_text='Bot orqali xabar yuborish uchun Telegram chat id.',
    )
    phone_number = models.CharField(
        max_length=30,
        blank=True,
        help_text='Dasturchi yoki manager telefon raqami.',
    )
    avatar = models.FileField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text='Profil uchun avatar rasmi.',
    )

    def telegram_url(self):
        """Telegram username bo'lsa profilga o'tish linkini qaytaradi."""
        if not self.telegram_username:
            return ''
        username = self.telegram_username.lstrip('@')
        return f'https://t.me/{username}'

    def default_avatar_url(self):
        """Avatar yuklanmagan bo'lsa default rasm URLini qaytaradi."""
        return f'https://api.dicebear.com/9.x/adventurer/svg?seed={self.user.username}'

    def avatar_url(self):
        """Yuklangan avatar yoki default avatar URLini qaytaradi."""
        if self.avatar:
            return self.avatar.url
        return self.default_avatar_url()

    def __str__(self):
        """Admin panelda foydalanuvchini roli bilan ko'rsatadi."""
        return f'{self.user.get_full_name() or self.user.username} - {self.get_role_display()}'


class Project(models.Model):
    """Bosh mutaxassis boshqaradigan loyiha ma'lumotlarini saqlaydi."""

    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    manager = models.ForeignKey(User, on_delete=models.CASCADE, related_name='managed_projects')
    created_at = models.DateTimeField(auto_now_add=True)

    def task_count(self):
        """Loyihadagi barcha vazifalar sonini qaytaradi."""
        return self.tasks.count()

    def progress_percent(self):
        """Loyiha progressini bajarilgan vazifalar ulushi orqali hisoblaydi."""
        total = self.tasks.count()
        if not total:
            return 0
        done = self.tasks.filter(status=Task.STATUS_DONE).count()
        return round((done / total) * 100)

    def __str__(self):
        """Admin panel va selectlarda loyiha nomini chiqaradi."""
        return self.name


class Task(models.Model):
    """Developerga biriktirilgan vazifa, muddati, statusi va topshirig'ini saqlaydi."""

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
    ]

    STATUS_TODO = 'todo'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [
        (STATUS_TODO, 'Yangi'),
        (STATUS_IN_PROGRESS, 'Jarayonda'),
        (STATUS_DONE, 'Bajarildi'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=180)
    description = models.TextField()
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    start_date = models.DateField()
    deadline = models.DateField()
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_TODO)
    progress = models.PositiveSmallIntegerField(default=0)
    submission_file = models.FileField(upload_to='submissions/', blank=True, null=True)
    developer_comment = models.TextField(blank=True)
    completion_requested = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def calculated_progress(self):
        """Status va muddatga qarab avtomatik progress foizini qaytaradi."""
        if self.status == self.STATUS_DONE:
            return 100
        today = timezone.localdate()
        if today <= self.start_date:
            time_progress = 0
        elif today >= self.deadline:
            time_progress = 95
        else:
            total_days = max((self.deadline - self.start_date).days, 1)
            passed_days = (today - self.start_date).days
            time_progress = round((passed_days / total_days) * 100)
        return max(self.progress, min(time_progress, 95))

    def is_late(self):
        """Vazifa muddati o'tib ketgan va hali bajarilmagan bo'lsa True qaytaradi."""
        return self.deadline < timezone.localdate() and self.status != self.STATUS_DONE

    def days_left(self):
        """Deadlinegacha necha kun qolganini qaytaradi."""
        return (self.deadline - timezone.localdate()).days

    def deadline_label(self):
        """Qolgan kunlarni foydalanuvchiga tushunarli matnga aylantiradi."""
        days = self.days_left()
        if self.status == self.STATUS_DONE:
            return translate_text('Bajarildi')
        if self.completion_requested:
            return translate_text("Manager tasdig'i kutilmoqda")
        if days < 0:
            return translate_text('{days} kun kechikdi').format(days=abs(days))
        if days == 0:
            return translate_text('Bugun oxirgi kun')
        return translate_text('{days} kun qoldi').format(days=days)

    def is_on_time(self):
        """Topshirilgan vazifa deadline ichida bajarilganini tekshiradi."""
        if self.status != self.STATUS_DONE or not self.submitted_at:
            return False
        return self.submitted_at.date() <= self.deadline

    def save(self, *args, **kwargs):
        """Done statusida progressni 100% qilib, topshirilgan vaqtni saqlaydi."""
        if self.status == self.STATUS_DONE:
            self.progress = 100
            if self.submitted_at is None:
                self.submitted_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        """Admin panel va ro'yxatlarda vazifa nomini chiqaradi."""
        return self.title
