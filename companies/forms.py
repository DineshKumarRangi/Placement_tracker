from django import forms

from accounts.forms import INPUT_CLS, SELECT_CLS, TEXTAREA_CLS
from companies.models import Application, Company, InterviewRound


class CompanyApplicationForm(forms.Form):
    """Combined form to add a custom company and track its application."""

    name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Razorpay'}),
    )
    job_role = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. SDE Intern / SDE-1'}),
    )
    package_ctc = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. 18 LPA'}),
    )
    location = forms.CharField(
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={'class': INPUT_CLS, 'placeholder': 'e.g. Bengaluru / Remote'}),
    )
    application_deadline = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
    )
    drive_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
    )
    status = forms.ChoiceField(
        choices=Application.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': SELECT_CLS}),
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2}),
    )


class ApplicationUpdateForm(forms.ModelForm):
    """Update an existing application's status, applied date, and notes."""

    class Meta:
        model = Application
        fields = ['status', 'applied_date', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': SELECT_CLS}),
            'applied_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 3}),
        }


class InterviewRoundForm(forms.ModelForm):
    """Add/edit an interview round for an application."""

    class Meta:
        model = InterviewRound
        fields = ['round_type', 'round_date', 'result', 'notes']
        widgets = {
            'round_type': forms.Select(attrs={'class': SELECT_CLS}),
            'round_date': forms.DateInput(attrs={'class': INPUT_CLS, 'type': 'date'}),
            'result': forms.Select(attrs={'class': SELECT_CLS}),
            'notes': forms.Textarea(attrs={'class': TEXTAREA_CLS, 'rows': 2, 'placeholder': 'Questions asked, feedback...'}),
        }
