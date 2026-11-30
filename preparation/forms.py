from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from preparation.models import AptitudeLog, Problem, RevisionRecord, SQLQuestion, SubjectProgress, Topic


class ProblemForm(forms.ModelForm):
    """Form for adding and editing DSA problems."""

    class Meta:
        model = Problem
        fields = [
            'title',
            'url',
            'platform',
            'topic',
            'difficulty',
            'status',
            'date_solved',
            'time_taken_minutes',
            'needs_revision',
            'notes',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Two Sum'}),
            'url': forms.URLInput(attrs={'class': INPUT_CLS, 'placeholder': 'https://leetcode.com/problems/two-sum/'}),
            'platform': forms.Select(attrs={'class': SELECT_CLS}),
            'topic': forms.Select(attrs={'class': SELECT_CLS}),
            'difficulty': forms.Select(attrs={'class': SELECT_CLS}),
            'status': forms.Select(attrs={'class': SELECT_CLS}),
            'date_solved': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'time_taken_minutes': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '1', 'placeholder': 'Minutes'}),
            'needs_revision': forms.CheckboxInput(
                attrs={'class': 'h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500'}
            ),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 3, 'placeholder': 'Approach, time/space complexity, edge cases...'}),
        }

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.student = student
        self.fields['topic'].queryset = Topic.objects.filter(category=Topic.CATEGORY_DSA)

    def clean_url(self):
        url = self.cleaned_data['url'].strip()
        if self.student:
            qs = Problem.objects.filter(student=self.student, url=url)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError('You have already added a problem with this URL.')
        return url


class SubjectProgressForm(forms.ModelForm):
    """Form for updating Core CS subject topic progress."""

    class Meta:
        model = SubjectProgress
        fields = ['status', 'confidence_rating', 'is_weak', 'last_revised_date', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': SELECT_CLS}),
            'confidence_rating': forms.Select(
                choices=[(i, f'{i} / 5') for i in range(1, 6)],
                attrs={'class': SELECT_CLS},
            ),
            'is_weak': forms.CheckboxInput(
                attrs={'class': 'h-4 w-4 rounded border-slate-600 bg-[#0B0F14] text-[#B7F34A] focus:ring-[#B7F34A]/20'}
            ),
            'last_revised_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Key takeaways or weak areas...'}),
        }


class AptitudeLogForm(forms.ModelForm):
    """Form for logging aptitude practice tests."""

    class Meta:
        model = AptitudeLog
        fields = [
            'category',
            'test_name',
            'total_questions',
            'correct_answers',
            'time_taken_minutes',
            'score',
            'date',
        ]
        widgets = {
            'category': forms.Select(attrs={'class': SELECT_CLS}),
            'test_name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Quant Mock Test #3'}),
            'total_questions': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '1'}),
            'correct_answers': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '0'}),
            'time_taken_minutes': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '1'}),
            'score': forms.NumberInput(attrs={'class': INPUT_CLS, 'step': '0.01', 'placeholder': 'Optional (defaults to correct)'}),
            'date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
        }

    def clean(self):
        cleaned = super().clean()
        total = cleaned.get('total_questions')
        correct = cleaned.get('correct_answers')
        if total is not None and correct is not None and correct > total:
            self.add_error('correct_answers', 'Correct answers cannot exceed total questions.')
        return cleaned


class SQLQuestionForm(forms.ModelForm):
    class Meta:
        model = SQLQuestion
        fields = ['title', 'url', 'topic', 'difficulty', 'status', 'query_notes', 'needs_revision', 'date_solved']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Find Second Highest Salary'}),
            'url': forms.URLInput(attrs={'class': INPUT_CLS, 'placeholder': 'https://leetcode.com/problems/...'}),
            'topic': forms.Select(attrs={'class': SELECT_CLS}),
            'difficulty': forms.Select(attrs={'class': SELECT_CLS}),
            'status': forms.Select(attrs={'class': SELECT_CLS}),
            'query_notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 4, 'placeholder': 'Your SQL query or key notes...'}),
            'needs_revision': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded border-slate-600 bg-[#0B0F14] text-[#B7F34A]'}),
            'date_solved': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
        }


class RevisionRecordForm(forms.ModelForm):
    """Form for logging a revision session."""

    class Meta:
        model = RevisionRecord
        fields = ['item_type', 'title', 'revised_at', 'notes']
        widgets = {
            'item_type': forms.Select(attrs={'class': SELECT_CLS}),
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. OS Deadlocks / Two Sum'}),
            'revised_at': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'What improved or needs another pass...'}),
        }
