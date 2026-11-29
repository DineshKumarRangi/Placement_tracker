from django.urls import path

from companies import views

app_name = 'companies'

urlpatterns = [
    path('', views.application_list_view, name='application_list'),
    path('drive/<int:company_id>/track/', views.apply_official_drive_view, name='apply_official_drive'),
    path('<int:pk>/', views.application_detail_view, name='application_detail'),
    path('<int:pk>/status/', views.application_status_update_view, name='application_status'),
    path('<int:pk>/delete/', views.application_delete_view, name='application_delete'),
    path('rounds/<int:pk>/delete/', views.round_delete_view, name='round_delete'),
]
