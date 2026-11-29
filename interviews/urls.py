from django.urls import path

from interviews import views

app_name = 'interviews'

urlpatterns = [
    path('mocks/', views.mock_list_view, name='mock_list'),
    path('mocks/<int:pk>/edit/', views.mock_edit_view, name='mock_edit'),
    path('mocks/<int:pk>/delete/', views.mock_delete_view, name='mock_delete'),
    path('resumes/', views.resume_list_view, name='resume_list'),
    path('resumes/<int:pk>/edit/', views.resume_edit_view, name='resume_edit'),
    path('resumes/<int:pk>/delete/', views.resume_delete_view, name='resume_delete'),
    path('resumes/<int:pk>/download/', views.resume_download_view, name='resume_download'),
]
