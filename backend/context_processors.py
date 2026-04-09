from .models import Profile, Task
from .translations import DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES


def developer_deadline_notifications(request):
    """Har bir developer sahifasiga deadline notificationlarini qo'shadi."""
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated:
        return {'deadline_notifications': [], 'deadline_notification_count': 0}

    if not hasattr(user, 'profile') or user.profile.role != Profile.ROLE_DEVELOPER:
        return {'deadline_notifications': [], 'deadline_notification_count': 0}

    notifications = Task.objects.filter(
        assigned_to=user,
        status__in=[Task.STATUS_TODO, Task.STATUS_IN_PROGRESS],
    ).select_related('project').order_by('deadline')[:5]

    return {
        'deadline_notifications': notifications,
        'deadline_notification_count': notifications.count(),
    }


def site_language_preferences(request):
    return {
        'site_language': getattr(request, 'site_language', DEFAULT_LANGUAGE),
        'site_languages': SUPPORTED_LANGUAGES,
    }
