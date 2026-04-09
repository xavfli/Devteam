from django.contrib import admin

from .models import Profile, Project, Task

admin.site.site_header = 'DevTeam Monitor Admin'
admin.site.site_title = 'DevTeam Admin'
admin.site.index_title = 'Jamoa monitoring boshqaruvi'


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin panelda foydalanuvchi rollarini boshqarish uchun sozlama."""

    list_display = ('user', 'role', 'specialization', 'phone_number', 'telegram_username', 'telegram_chat_id')
    list_filter = ('role', 'specialization')
    search_fields = ('user__username', 'user__first_name', 'user__last_name')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    """Admin panelda loyihalar ro'yxatini qulay ko'rsatadi."""

    list_display = ('name', 'manager', 'created_at')
    search_fields = ('name', 'manager__username')


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    """Admin panelda vazifalar monitoringi uchun ro'yxat sozlamalari."""

    list_display = ('title', 'project', 'assigned_to', 'deadline', 'priority', 'status', 'progress')
    list_filter = ('status', 'priority', 'deadline')
    search_fields = ('title', 'description', 'assigned_to__username', 'project__name')
