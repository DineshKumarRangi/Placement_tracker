from django import forms
from .models import Task, Problem, Application


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        exclude = ["user"]
        widgets = {"due_date": forms.DateInput(attrs={"type": "date"}),
                   "notes": forms.Textarea(attrs={"rows": 3})}


class ProblemForm(forms.ModelForm):
    class Meta:
        model = Problem
        exclude = ["user"]


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        exclude = ["user"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"}),
                   "notes": forms.Textarea(attrs={"rows": 3})}
