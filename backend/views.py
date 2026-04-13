from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import DeveloperCreateForm, DeveloperTaskForm, ManagerTaskFileForm, ProfileEditForm, ProjectForm, TaskForm
from .models import Profile, Project, Task
from .notifications import send_telegram_notification
from .translations import DEFAULT_LANGUAGE, normalize_language, translate_text


def get_user_profile(user):
    """Foydalanuvchi profilini xavfsiz olib, yo'q bo'lsa developer profili yaratadi."""
    profile, _ = Profile.objects.get_or_create(
        user=user,
        defaults={'role': Profile.ROLE_DEVELOPER, 'specialization': Profile.SPECIALIZATION_OTHER},
    )
    return profile


def tr(request, text):
    """Request tiliga mos matnni qaytaradi."""
    language = getattr(request, 'site_language', DEFAULT_LANGUAGE)
    return translate_text(text, language)


def manager_required(view_func):
    """Faqat manager rolidagi foydalanuvchilarga viewga kirishga ruxsat beradi."""
    @login_required
    def wrapper(request, *args, **kwargs):
        profile = get_user_profile(request.user)
        if profile.role != Profile.ROLE_MANAGER:
            messages.error(request, tr(request, 'Bu sahifa faqat bosh mutaxassis uchun.'))
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)

    return wrapper


@login_required
def set_language(request):
    """Foydalanuvchi tanlagan tilni sessiyada saqlaydi."""
    if request.method == 'POST':
        request.session['site_language'] = normalize_language(request.POST.get('language', DEFAULT_LANGUAGE))
    return redirect(request.POST.get('next') or request.META.get('HTTP_REFERER') or 'dashboard')


def calculate_developer_stats(developer, tasks=None):
    """Developer task statistikasi va bajarilish foizini hisoblaydi."""
    tasks = tasks if tasks is not None else developer.tasks.all()
    nearest_task = tasks.exclude(status=Task.STATUS_DONE).order_by('deadline').first()
    total = tasks.count()
    done = tasks.filter(status=Task.STATUS_DONE).count()
    on_time = sum(1 for task in tasks if task.is_on_time())
    late = sum(1 for task in tasks if task.is_late())
    efficiency = round((on_time / total) * 100) if total else 0
    completion_percent = round((done / total) * 100) if total else 0
    return {
        'developer': developer,
        'total': total,
        'done': done,
        'on_time': on_time,
        'late': late,
        'efficiency': efficiency,
        'completion_percent': completion_percent,
        'nearest_task': nearest_task,
    }


def get_developer_or_404(developer_id):
    """Faqat developer rolidagi foydalanuvchi profilini qaytaradi."""
    return get_object_or_404(
        User.objects.select_related('profile'),
        id=developer_id,
        profile__role=Profile.ROLE_DEVELOPER,
    )


def get_manager_or_404(manager_id):
    """Faqat manager rolidagi foydalanuvchi profilini qaytaradi."""
    return get_object_or_404(
        User.objects.select_related('profile'),
        id=manager_id,
        profile__role=Profile.ROLE_MANAGER,
    )


def build_project_summary(project):
    """Dashboard va boshqa sahifalar uchun loyiha progress qisqacha ma'lumotini tayyorlaydi."""
    total_tasks = project.tasks.count()
    done_tasks = project.tasks.filter(status=Task.STATUS_DONE).count()
    progress_percent = round((done_tasks / total_tasks) * 100) if total_tasks else 0
    return {
        'id': project.id,
        'name': project.name,
        'task_count': total_tasks,
        'done_count': done_tasks,
        'progress_percent': progress_percent,
    }


def build_developer_project_summary(project, developer):
    """Developer uchun faqat o'ziga tegishli loyiha tasklari bo'yicha qisqacha ma'lumot."""
    tasks = project.tasks.filter(assigned_to=developer)
    total_tasks = tasks.count()
    done_tasks = tasks.filter(status=Task.STATUS_DONE).count()
    progress_percent = round((done_tasks / total_tasks) * 100) if total_tasks else 0
    nearest_task = tasks.exclude(status=Task.STATUS_DONE).order_by('deadline').first()
    return {
        'id': project.id,
        'name': project.name,
        'task_count': total_tasks,
        'done_count': done_tasks,
        'progress_percent': progress_percent,
        'nearest_task': nearest_task,
        'manager': project.manager,
    }


def build_manager_dashboard_context(user, profile):
    """Manager bo'limlari uchun umumiy contextni tayyorlaydi."""
    if user.is_superuser:
        projects = Project.objects.all().prefetch_related('tasks').order_by('-id')
        tasks = Task.objects.all().select_related('project', 'assigned_to')
    else:
        projects = Project.objects.filter(manager=user).prefetch_related('tasks').order_by('-id')
        tasks = Task.objects.filter(project__manager=user).select_related('project', 'assigned_to')
    project_cards = [build_project_summary(project) for project in projects]
    active_project_cards = [project for project in project_cards if project['progress_percent'] < 100]
    completed_project_cards = [project for project in project_cards if project['progress_percent'] >= 100]
    developers = User.objects.filter(profile__role=Profile.ROLE_DEVELOPER, is_active=True).order_by('first_name', 'username')
    return {
        'profile': profile,
        'project_cards': active_project_cards,
        'completed_project_cards': completed_project_cards,
        'project_cards_preview': active_project_cards[:3],
        'late_tasks': [task for task in tasks if task.is_late()],
        'developer_stats': [calculate_developer_stats(dev) for dev in developers],
    }


def build_developer_dashboard_context(user, profile):
    """Developer bo'limlari uchun umumiy contextni tayyorlaydi."""
    tasks = Task.objects.filter(assigned_to=user).select_related('project', 'project__manager')
    active_tasks = tasks.exclude(status=Task.STATUS_DONE).order_by('deadline', 'id')
    completed_tasks = tasks.filter(status=Task.STATUS_DONE).order_by('-submitted_at', '-id')
    today = timezone.localdate()
    projects = Project.objects.filter(tasks__assigned_to=user).select_related('manager').distinct().order_by('-id')
    project_cards = [build_developer_project_summary(project, user) for project in projects]
    active_project_cards = [project for project in project_cards if project['progress_percent'] < 100]
    completed_project_cards = [project for project in project_cards if project['progress_percent'] >= 100]
    return {
        'profile': profile,
        'tasks': tasks,
        'active_tasks': active_tasks,
        'completed_tasks': completed_tasks,
        'dashboard_tasks_preview': list(active_tasks[:2]),
        'project_cards': active_project_cards,
        'completed_project_cards': completed_project_cards,
        'project_cards_preview': active_project_cards[:2],
        'late_tasks': [task for task in tasks if task.is_late()],
        'deadline_today_tasks': [
            task for task in tasks
            if task.deadline == today and task.status != Task.STATUS_DONE
        ],
        'ring_tasks': tasks.exclude(status=Task.STATUS_DONE).filter(
            deadline=today + timedelta(days=2),
        ).order_by('project__name', 'deadline'),
        'done_count': tasks.filter(status=Task.STATUS_DONE).count(),
        'total_count': tasks.count(),
    }


@login_required
def dashboard(request):
    """Rolga qarab manager yoki developer dashboardini ko'rsatadi."""
    profile = get_user_profile(request.user)
    if profile.role == Profile.ROLE_MANAGER:
        return render(request, 'dashboard.html', build_manager_dashboard_context(request.user, profile))
    return render(request, 'developer_dashboard.html', build_developer_dashboard_context(request.user, profile))


@manager_required
def manager_deadlines_view(request):
    """Manager uchun deadline alert bo'limi."""
    context = build_manager_dashboard_context(request.user, get_user_profile(request.user))
    return render(request, 'manager_deadlines.html', context)


@manager_required
def manager_developers_view(request):
    """Manager uchun developer task holati bo'limi."""
    context = build_manager_dashboard_context(request.user, get_user_profile(request.user))
    return render(request, 'manager_developers.html', context)


@manager_required
def manager_projects_view(request):
    """Manager uchun barcha loyihalar bo'limi."""
    context = build_manager_dashboard_context(request.user, get_user_profile(request.user))
    return render(request, 'manager_projects.html', context)


@manager_required
def manager_completed_view(request):
    """Manager uchun tugatilgan loyihalar bo'limi."""
    context = build_manager_dashboard_context(request.user, get_user_profile(request.user))
    return render(request, 'manager_completed.html', context)


@login_required
def developer_upcoming_view(request):
    """Developer uchun 2 kun qolgan vazifalar bo'limi."""
    profile = get_user_profile(request.user)
    if profile.role != Profile.ROLE_DEVELOPER:
        messages.error(request, 'Bu sahifa faqat developer uchun.')
        return redirect('dashboard')
    return render(request, 'developer_upcoming.html', build_developer_dashboard_context(request.user, profile))


@login_required
def developer_projects_view(request):
    """Developer uchun o'zi ishlayotgan loyihalar bo'limi."""
    profile = get_user_profile(request.user)
    if profile.role != Profile.ROLE_DEVELOPER:
        messages.error(request, 'Bu sahifa faqat developer uchun.')
        return redirect('dashboard')
    return render(request, 'developer_projects.html', build_developer_dashboard_context(request.user, profile))


@login_required
def developer_completed_projects_view(request):
    """Developer uchun tugatilgan loyihalar bo'limi."""
    profile = get_user_profile(request.user)
    if profile.role != Profile.ROLE_DEVELOPER:
        messages.error(request, 'Bu sahifa faqat developer uchun.')
        return redirect('dashboard')
    return render(request, 'developer_completed_projects.html', build_developer_dashboard_context(request.user, profile))


@login_required
def developer_tasks_view(request):
    """Developer uchun tugallanmagan vazifalar bo'limi."""
    profile = get_user_profile(request.user)
    if profile.role != Profile.ROLE_DEVELOPER:
        messages.error(request, 'Bu sahifa faqat developer uchun.')
        return redirect('dashboard')
    return render(request, 'developer_tasks.html', build_developer_dashboard_context(request.user, profile))


@login_required
def developer_completed_view(request):
    """Developer uchun tugatilgan vazifalar bo'limi."""
    profile = get_user_profile(request.user)
    if profile.role != Profile.ROLE_DEVELOPER:
        messages.error(request, 'Bu sahifa faqat developer uchun.')
        return redirect('dashboard')
    return render(request, 'developer_completed.html', build_developer_dashboard_context(request.user, profile))


@manager_required
def project_create(request):
    """Manager uchun yangi loyiha yaratish sahifasi."""
    form = ProjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.manager = request.user
        project.save()
        messages.success(request, 'Loyiha yaratildi.')
        return redirect('dashboard')
    return render(request, 'project_form.html', {'form': form})


@manager_required
def task_create(request):
    """Manager uchun yangi vazifa yaratish va developerga biriktirish sahifasi."""
    fixed_project = None
    project_id = request.GET.get('project') or request.POST.get('project')
    if not project_id:
        messages.error(request, 'Vazifa faqat loyiha ichidan qo‘shiladi.')
        return redirect('dashboard')

    fixed_project = get_object_or_404(Project, id=project_id)
    if not request.user.is_superuser and fixed_project.manager != request.user:
        messages.error(request, 'Bu loyihaga vazifa qo‘shishga ruxsat yo‘q.')
        return redirect('dashboard')

    form = TaskForm(request.POST or None, request.FILES or None, manager=request.user, fixed_project=fixed_project)
    if request.method == 'POST' and form.is_valid():
        task = form.save()
        developer_profile = get_user_profile(task.assigned_to)
        send_telegram_notification(
            f'Yangi vazifa: {task.title} -> {task.assigned_to.username}. Deadline: {task.deadline_label()}',
            chat_id=developer_profile.telegram_chat_id,
        )
        messages.success(request, f'Vazifa yaratildi. Developer dashboardida qo‘ng‘iroq alert chiqadi: {task.deadline_label()}.')
        return redirect('project_detail', project_id=task.project_id)
    return render(request, 'task_form.html', {'form': form, 'fixed_project': fixed_project})


@manager_required
def developer_create(request):
    """Manager yangi developer qo'shishi uchun view."""
    form = DeveloperCreateForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        developer = form.save()
        messages.success(request, f'{developer.username} developer sifatida qo‘shildi.')
        return redirect('developer_profile', developer_id=developer.id)
    return render(request, 'developer_form.html', {'form': form, 'title': "Yangi dasturchi qo'shish"})


@manager_required
def developer_remove(request, developer_id):
    """Developer tasklarini saqlagan holda uni faol jamoadan chiqaradi."""
    developer = get_developer_or_404(developer_id)
    if request.method != 'POST':
        messages.error(request, 'Developer faqat tasdiqlash orqali chiqariladi.')
        return redirect('developer_profile', developer_id=developer.id)
    developer.is_active = False
    developer.save(update_fields=['is_active'])
    messages.success(request, f'{developer.username} jamoadan chiqarildi. Avvalgi tasklari saqlanib qoldi.')
    return redirect('dashboard')


@manager_required
def project_delete(request, project_id):
    """Manager loyihani faqat tasdiqlash orqali o'chiradi."""
    project = get_object_or_404(Project, id=project_id)
    if not request.user.is_superuser and project.manager != request.user:
        messages.error(request, 'Bu loyihani o‘chirishga ruxsat yo‘q.')
        return redirect('dashboard')
    project_name = project.name
    if request.method == 'POST':
        project.delete()
        messages.success(request, f'{project_name} loyihasi o‘chirildi.')
        return redirect('dashboard')
    messages.error(request, 'Loyihani o‘chirish faqat tasdiqlash orqali bajariladi.')
    return redirect('project_detail', project_id=project.id)


@login_required
def project_detail(request, project_id):
    """Project card bosilganda ichki monitoring sahifasini chiqaradi."""
    project = get_object_or_404(Project, id=project_id)
    profile = get_user_profile(request.user)
    developer_has_task = project.tasks.filter(assigned_to=request.user).exists()
    manager_can_view = profile.role == Profile.ROLE_MANAGER and (request.user.is_superuser or project.manager == request.user)
    if not manager_can_view and not developer_has_task:
        messages.error(request, 'Bu loyihani ko‘rishga ruxsat yo‘q.')
        return redirect('dashboard')
    tasks = list(project.tasks.select_related('assigned_to').order_by('deadline'))
    developers = User.objects.filter(tasks__project=project).distinct()
    total_tasks = len(tasks)
    done_tasks = sum(1 for task in tasks if task.status == Task.STATUS_DONE)
    in_progress_tasks = sum(1 for task in tasks if task.status == Task.STATUS_IN_PROGRESS)
    todo_tasks = sum(1 for task in tasks if task.status == Task.STATUS_TODO)
    late_tasks = sum(1 for task in tasks if task.is_late())
    context = {
        'project': project,
        'tasks': tasks,
        'developers': developers,
        'developer_stats': [calculate_developer_stats(dev, tasks=dev.tasks.filter(project=project)) for dev in developers],
        'can_manage_project': manager_can_view,
        'project_progress': round((done_tasks / total_tasks) * 100) if total_tasks else 0,
        'project_total_tasks': total_tasks,
        'project_done_tasks': done_tasks,
        'project_in_progress_tasks': in_progress_tasks,
        'project_todo_tasks': todo_tasks,
        'project_late_tasks': late_tasks,
    }
    return render(request, 'project.html', context)


@login_required
def developer_profile(request, developer_id):
    """Manager developer profilini, developer esa o'z profilini ko'rsatadi."""
    developer = get_developer_or_404(developer_id)
    requester_profile = get_user_profile(request.user)
    if requester_profile.role != Profile.ROLE_MANAGER and request.user != developer:
        messages.error(request, 'Bu developer profili sizga tegishli emas.')
        return redirect('dashboard')
    tasks = developer.tasks.select_related('project').order_by('-created_at')
    context = {
        'developer': developer,
        'profile': developer.profile,
        'stats': calculate_developer_stats(developer),
        'tasks': tasks,
        'can_manage_developer': requester_profile.role == Profile.ROLE_MANAGER,
    }
    return render(request, 'developer_profile.html', context)


@login_required
def profile_edit(request, user_id):
    """Manager developer/manager profilini, developer esa o'z profilini tahrirlaydi."""
    target_user = get_object_or_404(User.objects.select_related('profile'), id=user_id)
    requester_profile = get_user_profile(request.user)
    can_edit = request.user == target_user or request.user.is_superuser
    if not can_edit:
        messages.error(request, 'Bu profilni tahrirlashga ruxsat yo‘q.')
        return redirect('dashboard')

    form = ProfileEditForm(request.POST or None, request.FILES or None, user=target_user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        if request.user == target_user:
            update_session_auth_hash(request, target_user)
        messages.success(request, 'Profil maʼlumotlari yangilandi.')
        if target_user.profile.role == Profile.ROLE_MANAGER:
            return redirect('manager_profile', manager_id=target_user.id)
        return redirect('developer_profile', developer_id=target_user.id)

    return render(request, 'profile_edit.html', {'form': form, 'target_user': target_user})


@login_required
def manager_profile(request, manager_id):
    """Manager profili: manager o'zi yoki unga ishlayotgan developerlar ko'radi."""
    manager = get_manager_or_404(manager_id)
    requester_profile = get_user_profile(request.user)

    is_own_profile = request.user == manager
    works_with_manager = Task.objects.filter(assigned_to=request.user, project__manager=manager).exists()
    if not is_own_profile and requester_profile.role != Profile.ROLE_MANAGER and not works_with_manager:
        messages.error(request, 'Bu manager profili sizga tegishli emas.')
        return redirect('dashboard')

    projects = Project.objects.filter(manager=manager).prefetch_related('tasks')
    tasks = Task.objects.filter(project__manager=manager).select_related('project', 'assigned_to').order_by('deadline')
    developers = User.objects.filter(tasks__project__manager=manager).distinct()
    context = {
        'manager': manager,
        'profile': manager.profile,
        'projects': projects,
        'task_count': tasks.count(),
        'done_count': tasks.filter(status=Task.STATUS_DONE).count(),
        'developer_count': developers.count(),
        'late_tasks': [task for task in tasks if task.is_late()],
        'can_view_manager_projects': requester_profile.role == Profile.ROLE_MANAGER,
        'can_edit_profile': request.user == manager or request.user.is_superuser,
    }
    return render(request, 'manager_profile.html', context)


@login_required
def task_detail(request, task_id):
    """Developer vazifani ochib status/progress/fayl topshirishi yoki manager ko'rishi uchun view."""
    task = get_object_or_404(Task.objects.select_related('project', 'assigned_to'), id=task_id)
    profile = get_user_profile(request.user)

    if profile.role != Profile.ROLE_MANAGER and task.assigned_to != request.user:
        messages.error(request, 'Bu vazifa sizga biriktirilmagan.')
        return redirect('dashboard')

    form = DeveloperTaskForm(request.POST or None, request.FILES or None, instance=task)
    manager_file_form = ManagerTaskFileForm(request.POST or None, request.FILES or None, instance=task)
    if request.method == 'POST':
        if profile.role == Profile.ROLE_MANAGER:
            if not request.user.is_superuser and task.project.manager != request.user:
                messages.error(request, "Bu vazifani tasdiqlashga ruxsat yo'q.")
                return redirect('dashboard')
            if request.POST.get('action') == 'approve_completion':
                task.status = Task.STATUS_DONE
                task.completion_requested = False
                task.save()
                messages.success(request, 'Vazifa manager tomonidan tasdiqlandi va bajarildi deb belgilandi.')
                return redirect('task_detail', task_id=task.id)
            if request.POST.get('action') == 'update_file' and manager_file_form.is_valid():
                manager_file_form.save()
                messages.success(request, 'Vazifa fayli yangilandi.')
                return redirect('task_detail', task_id=task.id)
            messages.error(request, "Manager faqat topshirilgan vazifani tasdiqlaydi yoki kuzatadi.")
            return redirect('task_detail', task_id=task.id)
        if form.is_valid():
            updated_task = form.save(commit=False)
            if updated_task.status == Task.STATUS_DONE:
                updated_task.status = Task.STATUS_IN_PROGRESS
                updated_task.completion_requested = True
                updated_task.progress = max(updated_task.progress, 95)
                updated_task.save()
                messages.success(request, 'Vazifa manager tasdig‘iga yuborildi. Tasdiqlanmaguncha Jarayonda turadi.')
            else:
                updated_task.completion_requested = False
                updated_task.save()
                messages.success(request, 'Vazifa maʼlumotlari yangilandi.')
            return redirect('task_detail', task_id=task.id)

    return render(
        request,
        'task_detail.html',
        {'task': task, 'form': form, 'profile': profile, 'manager_file_form': manager_file_form},
    )


@manager_required
def task_delete(request, task_id):
    """Manager vazifani tasdiqlash orqali o'chiradi."""
    task = get_object_or_404(Task.objects.select_related('project'), id=task_id)
    if not request.user.is_superuser and task.project.manager != request.user:
        messages.error(request, 'Bu vazifani o‘chirishga ruxsat yo‘q.')
        return redirect('dashboard')
    project_id = task.project_id
    task_title = task.title
    if request.method == 'POST':
        task.delete()
        messages.success(request, f'{task_title} vazifasi o‘chirildi.')
        return redirect('project_detail', project_id=project_id)
    messages.error(request, 'Vazifani o‘chirish faqat tasdiqlash orqali bajariladi.')
    return redirect('task_detail', task_id=task.id)
