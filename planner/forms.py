from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from planner.models import StudySession, StudyTask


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


class StudySessionForm(forms.ModelForm):
    """Form for logging focused study sessions."""

    class Meta:
        model = StudySession
        fields = ['subject', 'topic', 'session_date', 'start_time', 'end_time', 'duration_minutes', 'notes', 'is_completed']
        widgets = {
            'subject': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. DSA / DBMS / System Design'}),
            'topic': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Graphs BFS & Shortest Path'}),
            'session_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'class': INPUT_CLS, 'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'class': INPUT_CLS, 'type': 'time'}),
            'duration_minutes': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '5', 'max': '720'}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Session summary & takeaways...'}),
            'is_completed': forms.CheckboxInput(
                attrs={'class': 'h-4 w-4 rounded border-slate-600 bg-[#0B0F14] text-[#B7F34A] focus:ring-[#B7F34A]/20'}
            ),
        }
