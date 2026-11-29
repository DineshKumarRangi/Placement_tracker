from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from interviews.models import MockInterview, Resume, ResumeChecklist

CHK_CLS = 'h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500'


class MockInterviewForm(forms.ModelForm):
    """Form for logging and editing mock interviews."""

    class Meta:
        model = MockInterview
        fields = [
            'interview_type',
            'interview_date',
            'interviewer_name',
            'self_rating',
            'topics_covered',
            'feedback',
            'improvement_notes',
        ]
        widgets = {
            'interview_type': forms.Select(attrs={'class': SELECT_CLS}),
            'interview_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'interviewer_name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Peer / Mentor / Platform'}),
            'self_rating': forms.Select(
                choices=[(i, f'{i} / 5') for i in range(1, 6)],
                attrs={'class': SELECT_CLS},
            ),
            'topics_covered': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Trees, OS Scheduling, STAR behavioral...'}),
            'feedback': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
            'improvement_notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }


class ResumeForm(forms.ModelForm):
    """Form for uploading a resume PDF and its normalized readiness checklist."""

    project_docs_ready = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    github_ready = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    linkedin_ready = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    skills_ready = forms.BooleanField(required=False, widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))

    class Meta:
        model = Resume
        fields = [
            'version_name',
            'version_number',
            'file',
            'is_active',
            'notes',
        ]
        widgets = {
            'version_name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. SDE Backend Resume'}),
            'version_number': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '1'}),
            'file': forms.ClearableFileInput(
                attrs={'class': 'block w-full text-xs text-slate-600 file:mr-3 file:rounded-xl file:border-0 file:bg-indigo-50 file:px-3.5 file:py-2 file:text-xs file:font-semibold file:text-indigo-700 hover:file:bg-indigo-100', 'accept': '.pdf'}
            ),
            'is_active': forms.CheckboxInput(attrs={'class': CHK_CLS}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            checklist = getattr(self.instance, 'checklist', None)
            if checklist:
                self.fields['project_docs_ready'].initial = checklist.project_docs_ready
                self.fields['github_ready'].initial = checklist.github_ready
                self.fields['linkedin_ready'].initial = checklist.linkedin_ready
                self.fields['skills_ready'].initial = checklist.skills_ready

    def save_checklist(self, resume):
        checklist, _ = ResumeChecklist.objects.get_or_create(resume=resume)
        checklist.project_docs_ready = self.cleaned_data.get('project_docs_ready', False)
        checklist.github_ready = self.cleaned_data.get('github_ready', False)
        checklist.linkedin_ready = self.cleaned_data.get('linkedin_ready', False)
        checklist.skills_ready = self.cleaned_data.get('skills_ready', False)
        checklist.save()
        return checklist
