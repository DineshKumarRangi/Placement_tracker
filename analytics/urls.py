from django.urls import path

from analytics import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_overview_view, name='overview'),
    path('export/csv/', views.export_csv_view, name='export_csv'),
]
