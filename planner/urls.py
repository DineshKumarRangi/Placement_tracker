from django.urls import path

from planner import views

app_name = 'planner'

urlpatterns = [
    path('', views.planner_view, name='planner'),
    path('<int:pk>/edit/', views.task_edit_view, name='task_edit'),
    path('<int:pk>/toggle/', views.task_toggle_view, name='task_toggle'),
    path('<int:pk>/delete/', views.task_delete_view, name='task_delete'),
    path('send-reminders/', views.send_email_reminder_view, name='send_reminders'),
    path('sessions/', views.session_list_view, name='session_list'),
    path('sessions/<int:pk>/delete/', views.session_delete_view, name='session_delete'),
]
