from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('prep/', include('preparation.urls')),
    path('companies/', include('companies.urls')),
    path('interviews/', include('interviews.urls')),
    path('planner/', include('planner.urls')),
    path('analytics/', include('analytics.urls')),
    path('resources/', include('resources.urls')),
]
