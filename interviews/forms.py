from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from interviews.models import MockInterview, Resume, ResumeChecklist

CHK_CLS = 'h-4 w-4 rounded border-slate-600 bg-[#0B0F14] text-[#B7F34A] focus:ring-[#B7F34A]/20'


class MockInterviewForm(forms.ModelForm):
    """Form for logging and editing mock interviews."""

    class Meta:
        model = MockInterview
        fields = [
            'company_name',
            'interview_type',
            'interview_date',
            'interviewer_name',
            'self_rating',
            'performance_score',
            'outcome',
            'topics_covered',
            'questions_asked',
            'strengths',
            'weaknesses',
            'feedback',
            'improvement_notes',
        ]
        widgets = {
            'company_name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Atlassian / Peer Mock'}),
            'interview_type': forms.Select(attrs={'class': SELECT_CLS}),
            'interview_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'interviewer_name': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Peer / Mentor / Platform'}),
            'self_rating': forms.Select(
                choices=[(i, f'{i} / 5') for i in range(1, 6)],
                attrs={'class': SELECT_CLS},
            ),
            'performance_score': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '0', 'max': '100', 'placeholder': '0-100'}),
            'outcome': forms.Select(attrs={'class': SELECT_CLS}),
            'topics_covered': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Trees, OS Scheduling, STAR behavioral...'}),
            'questions_asked': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'List key questions asked...'}),
            'strengths': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'What went well...'}),
            'weaknesses': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Areas needing work...'}),
            'feedback': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
            'improvement_notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }


class ResumeForm(forms.ModelForm):
    """Form for uploading a resume PDF and its normalized 9-point readiness checklist."""

    CHECKLIST_FIELDS = [
        'contact_ready',
        'education_ready',
        'skills_ready',
        'project_docs_ready',
        'internship_ready',
        'certifications_ready',
        'achievements_ready',
        'github_ready',
        'linkedin_ready',
    ]

    contact_ready = forms.BooleanField(required=False, label='Contact Details', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    education_ready = forms.BooleanField(required=False, label='Education Section', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    skills_ready = forms.BooleanField(required=False, label='Technical Skills', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    project_docs_ready = forms.BooleanField(required=False, label='Projects Highlighted', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    internship_ready = forms.BooleanField(required=False, label='Internship Experience', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    certifications_ready = forms.BooleanField(required=False, label='Certifications', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    achievements_ready = forms.BooleanField(required=False, label='Achievements', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    github_ready = forms.BooleanField(required=False, label='GitHub Profile', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))
    linkedin_ready = forms.BooleanField(required=False, label='LinkedIn Profile', widget=forms.CheckboxInput(attrs={'class': CHK_CLS}))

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
                attrs={'class': 'block w-full text-xs text-slate-400 file:mr-3 file:rounded-xl file:border-0 file:bg-[#B7F34A]/15 file:px-3.5 file:py-2 file:text-xs file:font-semibold file:text-[#B7F34A] hover:file:bg-[#B7F34A]/25', 'accept': '.pdf'}
            ),
            'is_active': forms.CheckboxInput(attrs={'class': CHK_CLS}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            checklist = getattr(self.instance, 'checklist', None)
            if checklist:
                for field_name in self.CHECKLIST_FIELDS:
                    self.fields[field_name].initial = getattr(checklist, field_name, False)

    def save_checklist(self, resume):
        checklist, _ = ResumeChecklist.objects.get_or_create(resume=resume)
        for field_name in self.CHECKLIST_FIELDS:
            setattr(checklist, field_name, self.cleaned_data.get(field_name, False))
        checklist.save()
        return checklist
