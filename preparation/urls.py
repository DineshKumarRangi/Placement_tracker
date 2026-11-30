from django.urls import path

from preparation import views

app_name = 'preparation'

urlpatterns = [
    path('dsa/', views.problem_list_view, name='problem_list'),
    path('dsa/<int:pk>/edit/', views.problem_edit_view, name='problem_edit'),
    path('dsa/<int:pk>/delete/', views.problem_delete_view, name='problem_delete'),
    path('dsa/<int:pk>/toggle-revision/', views.problem_toggle_revision_view, name='problem_toggle_revision'),
    path('dsa/curated/<int:pk>/import/', views.import_curated_problem_view, name='import_curated_problem'),
    path('subjects/', views.subject_list_view, name='subject_list'),
    path('subjects/<int:topic_id>/update/', views.subject_update_view, name='subject_update'),
    path('aptitude/', views.aptitude_list_view, name='aptitude_list'),
    path('aptitude/<int:pk>/delete/', views.aptitude_delete_view, name='aptitude_delete'),
    path('sql/', views.sql_list_view, name='sql_list'),
    path('sql/<int:pk>/edit/', views.sql_edit_view, name='sql_edit'),
    path('sql/<int:pk>/delete/', views.sql_delete_view, name='sql_delete'),
    path('sql/<int:pk>/toggle-revision/', views.sql_toggle_revision_view, name='sql_toggle_revision'),
    path('weak-topics/', views.weak_topics_view, name='weak_topics'),
    path('revisions/<int:pk>/delete/', views.revision_delete_view, name='revision_delete'),
]
