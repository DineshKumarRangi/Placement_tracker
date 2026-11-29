from django.contrib.auth import views as auth
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("login/", auth.LoginView.as_view(), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("signup/", views.signup, name="signup"),
]
for key, slug, (L, C, U, D) in [("task", "tasks", views.tasks), ("problem", "problems", views.problems), ("app", "applications", views.apps)]:
    urlpatterns += [
        path(f"{slug}/", L.as_view(), name=f"{key}_list"),
        path(f"{slug}/new/", C.as_view(), name=f"{key}_add"),
        path(f"{slug}/<int:pk>/edit/", U.as_view(), name=f"{key}_edit"),
        path(f"{slug}/<int:pk>/delete/", D.as_view(), name=f"{key}_delete"),
    ]
