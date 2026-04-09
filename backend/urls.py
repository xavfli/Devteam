from django.urls import path

from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('set-language/', views.set_language, name='set_language'),
    path('manager/deadlines/', views.manager_deadlines_view, name='manager_deadlines'),
    path('manager/developers/', views.manager_developers_view, name='manager_developers'),
    path('manager/projects/', views.manager_projects_view, name='manager_projects'),
    path('manager/completed/', views.manager_completed_view, name='manager_completed'),
    path('developer/upcoming/', views.developer_upcoming_view, name='developer_upcoming'),
    path('developer/projects/', views.developer_projects_view, name='developer_projects'),
    path('developer/projects/completed/', views.developer_completed_projects_view, name='developer_completed_projects'),
    path('developer/tasks/', views.developer_tasks_view, name='developer_tasks'),
    path('developer/completed/', views.developer_completed_view, name='developer_completed'),
    path('projects/new/', views.project_create, name='project_create'),
    path('projects/<int:project_id>/', views.project_detail, name='project_detail'),
    path('projects/<int:project_id>/delete/', views.project_delete, name='project_delete'),
    path('developers/new/', views.developer_create, name='developer_create'),
    path('developers/<int:developer_id>/', views.developer_profile, name='developer_profile'),
    path('developers/<int:developer_id>/remove/', views.developer_remove, name='developer_remove'),
    path('managers/<int:manager_id>/', views.manager_profile, name='manager_profile'),
    path('profiles/<int:user_id>/edit/', views.profile_edit, name='profile_edit'),
    path('tasks/new/', views.task_create, name='task_create'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>/delete/', views.task_delete, name='task_delete'),
]
