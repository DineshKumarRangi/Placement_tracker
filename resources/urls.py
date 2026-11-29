from django.urls import path

from resources import views

app_name = 'resources'

urlpatterns = [
    path('', views.student_resources_view, name='student_resources'),
    path('admin/students/', views.admin_students_view, name='admin_students'),
    path('admin/students/<int:pk>/', views.admin_student_detail_view, name='admin_student_detail'),
    path('admin/students/<int:pk>/toggle/', views.admin_student_toggle_active_view, name='admin_student_toggle'),
    path('admin/topics/', views.admin_topics_view, name='admin_topics'),
    path('admin/topics/<int:pk>/delete/', views.admin_topic_delete_view, name='admin_topic_delete'),
    path('admin/apt-categories/<int:pk>/delete/', views.admin_apt_cat_delete_view, name='admin_apt_cat_delete'),
    path('admin/curated-problems/', views.admin_curated_problems_view, name='admin_curated_problems'),
    path('admin/curated-problems/<int:pk>/delete/', views.admin_curated_problem_delete_view, name='admin_curated_problem_delete'),
    path('admin/companies/', views.admin_companies_view, name='admin_companies'),
    path('admin/companies/<int:pk>/delete/', views.admin_company_delete_view, name='admin_company_delete'),
    path('admin/resources/', views.admin_resources_view, name='admin_resources'),
    path('admin/resources/<int:pk>/delete/', views.admin_resource_delete_view, name='admin_resource_delete'),
    path('admin/announcements/', views.admin_announcements_view, name='admin_announcements'),
    path('admin/announcements/<int:pk>/delete/', views.admin_announcement_delete_view, name='admin_announcement_delete'),
    path('admin/reports/', views.admin_reports_view, name='admin_reports'),
    path('admin/settings/', views.admin_settings_view, name='admin_settings'),
]
