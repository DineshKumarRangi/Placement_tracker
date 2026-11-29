from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import ListView, CreateView, UpdateView, DeleteView

from .forms import TaskForm, ProblemForm, ApplicationForm
from .models import Task, Problem, Application


def signup(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    u = request.user
    tasks, problems, apps = Task.objects.filter(user=u), Problem.objects.filter(user=u), Application.objects.filter(user=u)
    total, done = tasks.count(), tasks.filter(status="done").count()
    by = lambda qs, f: dict(qs.values_list(f).annotate(n=Count("id")))
    diff, app_status = by(problems, "difficulty"), by(apps, "status")
    ctx = {
        "total": total, "done": done, "percent": round(done * 100 / total) if total else 0,
        "solved": problems.exclude(status="stuck").count(),
        "diff": [(label, diff.get(k, 0)) for k, label in Problem.DIFFICULTY],
        "pipeline": [(label, app_status.get(k, 0)) for k, label in Application.STATUSES],
        "upcoming": tasks.exclude(status="done").filter(due_date__isnull=False).order_by("due_date")[:5],
        "today": timezone.localdate(),
    }
    return render(request, "dashboard.html", ctx)


class Own(LoginRequiredMixin):
    def get_queryset(self):
        return self.model.objects.filter(user=self.request.user)


class Save(Own):
    template_name = "form.html"

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


def crud(model, form, key, columns):
    """Builds list/add/edit/delete views for one model."""
    name = model._meta.verbose_name
    url = reverse_lazy(f"{key}_list")

    class L(Own, ListView):
        template_name = "list.html"

        def get_queryset(self):
            qs = super().get_queryset()
            s = self.request.GET.get("status")
            return qs.filter(status=s) if s else qs

        def get_context_data(self, **kw):
            c = super().get_context_data(**kw)
            def val(o, f):
                d = getattr(o, f"get_{f}_display", None)
                return d() if d else getattr(o, f)
            c.update(key=key, name=name, headers=[model._meta.get_field(f).verbose_name.title() for f in columns],
                     rows=[(o, [(f, val(o, f)) for f in columns]) for o in c["object_list"]],
                     statuses=model.STATUSES, current=self.request.GET.get("status", ""))
            return c

    class C(Save, CreateView):
        success_url = url
    class U(Save, UpdateView):
        success_url = url
    class D(Own, DeleteView):
        template_name = "confirm_delete.html"
        success_url = url
    for v in (C, U):
        v.model, v.form_class, v.extra_context = model, form, {"key": key, "name": name}
    L.model = D.model = model
    D.extra_context = {"key": key, "name": name}
    return L, C, U, D


tasks = crud(Task, TaskForm, "task", ["title", "category", "priority", "due_date", "status"])
problems = crud(Problem, ProblemForm, "problem", ["title", "platform", "topic", "difficulty", "status"])
apps = crud(Application, ApplicationForm, "app", ["company", "role", "date", "status"])
