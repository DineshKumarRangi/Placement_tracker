from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm

from accounts.models import Goal, Project, StudentProfile, User

INPUT_CLS = (
    'w-full rounded-xl border border-slate-700/60 bg-[#0B0F14] px-3.5 py-2.5 text-sm '
    'text-slate-100 placeholder-slate-500 transition '
    'focus:border-[#B7F34A] focus:outline-none focus:ring-2 focus:ring-[#B7F34A]/15'
)
SELECT_CLS = (
    'w-full rounded-xl border border-slate-700/60 bg-[#0B0F14] px-3.5 py-2.5 text-sm '
    'text-slate-100 transition '
    'focus:border-[#B7F34A] focus:outline-none focus:ring-2 focus:ring-[#B7F34A]/15'
)
TEXTAREA_CLS = INPUT_CLS + ' min-h-[88px] resize-y'


class StudentRegistrationForm(UserCreationForm):
    """Registration form for new students. Always assigns the student role."""

    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    college = forms.CharField(max_length=200, required=False)
    branch = forms.CharField(max_length=100, required=False)
    graduation_year = forms.IntegerField(required=False, min_value=2000, max_value=2100)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            field.widget.attrs.setdefault('class', INPUT_CLS)
        self.fields['username'].widget.attrs['placeholder'] = 'e.g. aarav_sharma'
        self.fields['first_name'].widget.attrs['placeholder'] = 'First name'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Last name'
        self.fields['email'].widget.attrs['placeholder'] = 'you@college.edu'
        self.fields['college'].widget.attrs['placeholder'] = 'College / University'
        self.fields['branch'].widget.attrs['placeholder'] = 'e.g. Computer Science'
        self.fields['graduation_year'].widget.attrs['placeholder'] = 'e.g. 2027'

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].lower().strip()
        user.role = User.ROLE_STUDENT
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                college=self.cleaned_data.get('college', ''),
                branch=self.cleaned_data.get('branch', ''),
                graduation_year=self.cleaned_data.get('graduation_year'),
            )
        return user


class LoginForm(AuthenticationForm):
    """Styled authentication form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update(
            {'class': INPUT_CLS, 'placeholder': 'Enter your username'}
        )
        self.fields['password'].widget.attrs.update(
            {'class': INPUT_CLS, 'placeholder': 'Enter your password'}
        )


class StyledPasswordChangeForm(PasswordChangeForm):
    """Styled password update form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': INPUT_CLS})


class UserBasicForm(forms.ModelForm):
    """Update basic user info (name and email)."""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': INPUT_CLS}),
            'last_name': forms.TextInput(attrs={'class': INPUT_CLS}),
            'email': forms.EmailInput(attrs={'class': INPUT_CLS}),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].lower().strip()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Another account already uses this email.')
        return email


class StudentProfileForm(forms.ModelForm):
    """Form for editing student academic & placement profile."""

    class Meta:
        model = StudentProfile
        fields = [
            'college',
            'branch',
            'graduation_year',
            'cgpa',
            'technical_skills',
            'target_job_roles',
            'target_companies',
            'weekly_study_hours_target',
        ]
        widgets = {
            'college': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Institute of Technology'}),
            'branch': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Computer Science & Engineering'}),
            'graduation_year': forms.NumberInput(attrs={'class': INPUT_CLS, 'placeholder': '2027'}),
            'cgpa': forms.NumberInput(attrs={'class': INPUT_CLS, 'step': '0.01', 'min': '0', 'max': '10'}),
            'technical_skills': forms.Textarea(
                attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Python, Django, C++, SQL, React'}
            ),
            'target_job_roles': forms.Textarea(
                attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'SDE-1, Backend Engineer'}
            ),
            'target_companies': forms.Textarea(
                attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Google, Atlassian, Razorpay'}
            ),
            'weekly_study_hours_target': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '1', 'max': '168'}),
        }


class GoalForm(forms.ModelForm):
    """Form for creating and updating student preparation goals."""

    class Meta:
        model = Goal
        fields = ['title', 'description', 'deadline', 'priority', 'completion_percentage', 'is_completed']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Solve 50 Graph & DP problems'}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 3}),
            'deadline': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'priority': forms.Select(attrs={'class': SELECT_CLS}),
            'completion_percentage': forms.NumberInput(attrs={'class': INPUT_CLS, 'min': '0', 'max': '100'}),
            'is_completed': forms.CheckboxInput(
                attrs={'class': 'h-4 w-4 rounded border-slate-600 bg-[#0B0F14] text-[#B7F34A] focus:ring-[#B7F34A]/20'}
            ),
        }


class ProjectForm(forms.ModelForm):
    """Form for creating and editing student portfolio projects."""

    class Meta:
        model = Project
        fields = ['title', 'tech_stack', 'description', 'github_url', 'live_url']
        widgets = {
            'title': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. PrepTrack SaaS Platform'}),
            'tech_stack': forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'Python, Django, SQLite, Tailwind CSS'}),
            'description': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 3, 'placeholder': 'Key features, architecture, and impact...'}),
            'github_url': forms.URLInput(attrs={'class': INPUT_CLS, 'placeholder': 'https://github.com/username/repo'}),
            'live_url': forms.URLInput(attrs={'class': INPUT_CLS, 'placeholder': 'https://yourproject.com'}),
        }
