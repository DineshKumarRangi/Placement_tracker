from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from companies.models import Company
from preparation.models import AptitudeCategory, CuratedProblem, Topic
from resources.models import Announcement, Resource


class TopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ['name', 'category', 'parent_subject', 'description', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Dynamic Programming or Process Scheduling'}),
            'category': forms.Select(attrs={'class': SELECT_CLS}),
            'parent_subject': forms.Select(attrs={'class': SELECT_CLS}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '0'}),
        }


class AptitudeCategoryForm(forms.ModelForm):
    class Meta:
        model = AptitudeCategory
        fields = ['name', 'description', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Quantitative Aptitude'}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '0'}),
        }


class CuratedProblemForm(forms.ModelForm):
    class Meta:
        model = CuratedProblem
        fields = ['title', 'url', 'platform', 'topic', 'difficulty', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS}),
            'url': forms.URLInput(attrs={'class': INPUT_CLS}),
            'platform': forms.Select(attrs={'class': SELECT_CLS}),
            'topic': forms.Select(attrs={'class': SELECT_CLS}),
            'difficulty': forms.Select(attrs={'class': SELECT_CLS}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['topic'].queryset = Topic.objects.filter(category=Topic.CATEGORY_DSA)


class OfficialCompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = [
            'name',
            'job_role',
            'package_ctc',
            'location',
            'application_deadline',
            'drive_date',
            'eligibility_criteria',
            'description',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Google'}),
            'job_role': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Software Engineer - University Grad'}),
            'package_ctc': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. 24 LPA'}),
            'location': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Bengaluru / Hyderabad'}),
            'application_deadline': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'drive_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'eligibility_criteria': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'CGPA >= 7.5, CSE/IT/ECE, No active backlogs'}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }


class ResourceForm(forms.ModelForm):
    class Meta:
        model = Resource
        fields = ['title', 'url', 'category', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS}),
            'url': forms.URLInput(attrs={'class': INPUT_CLS}),
            'category': forms.Select(attrs={'class': SELECT_CLS}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'priority', 'target_branch', 'target_grad_year', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS}),
            'content': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 3}),
            'priority': forms.Select(attrs={'class': SELECT_CLS}),
            'target_branch': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Optional (blank = all branches)'}),
            'target_grad_year': forms.NumberInput(attrs={'class': INPUT_CLS, 'placeholder': 'Optional (e.g. 2027)'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'h-4 w-4 rounded border-slate-300 text-indigo-600'}),
        }
