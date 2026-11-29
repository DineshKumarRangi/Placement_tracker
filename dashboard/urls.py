from django.urls import path

from dashboard import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.student_dashboard_view, name='student_home'),
    path('admin-portal/', views.admin_dashboard_view, name='admin_home'),
]
