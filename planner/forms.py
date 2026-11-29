from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from planner.models import StudyTask


class StudyTaskForm(forms.ModelForm):
    """Form for creating and editing study planner tasks."""

    class Meta:
        model = StudyTask
        fields = ['title', 'category', 'task_date', 'duration_minutes', 'priority', 'recurrence', 'notes']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Solve 3 Dynamic Programming problems'}),
            'category': forms.Select(attrs={'class': SELECT_CLS}),
            'task_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'duration_minutes': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '5', 'max': '720'}),
            'priority': forms.Select(attrs={'class': SELECT_CLS}),
            'recurrence': forms.Select(attrs={'class': SELECT_CLS}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }
