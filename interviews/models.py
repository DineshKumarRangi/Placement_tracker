import os

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from core.models import TimeStampedModel


def validate_pdf_file(value):
    """Ensure uploaded resume is a PDF and under 5 MB."""
    ext = os.path.splitext(value.name)[1].lower()
    if ext != '.pdf':
        raise ValidationError('Only PDF files (.pdf) are allowed for resumes.')
    max_size = 5 * 1024 * 1024
    if value.size > max_size:
        raise ValidationError('Resume file size must be under 5 MB.')


class MockInterview(TimeStampedModel):
    """Mock interview session logged by a student."""

    TYPE_TECHNICAL = 'technical'
    TYPE_DSA = 'dsa'
    TYPE_SYSTEM_DESIGN = 'system_design'
    TYPE_CORE_CS = 'core_cs'
    TYPE_HR = 'hr'
    TYPE_MANAGERIAL = 'managerial'
    TYPE_CHOICES = [
        (TYPE_TECHNICAL, 'Technical Interview'),
        (TYPE_DSA, 'DSA & Problem Solving'),
        (TYPE_SYSTEM_DESIGN, 'System Design'),
        (TYPE_CORE_CS, 'Core CS Subjects'),
        (TYPE_HR, 'HR & Behavioral'),
        (TYPE_MANAGERIAL, 'Managerial Interview'),
    ]

    OUTCOME_PENDING = 'pending'
    OUTCOME_PASSED = 'passed'
    OUTCOME_NEEDS_WORK = 'needs_work'
    OUTCOME_CHOICES = [
        (OUTCOME_PENDING, 'Pending'),
        (OUTCOME_PASSED, 'Passed / Strong'),
        (OUTCOME_NEEDS_WORK, 'Needs Improvement'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mock_interviews',
    )
    company_name = models.CharField(max_length=150, blank=True)
    interview_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_TECHNICAL)
    interview_date = models.DateField(default=timezone.localdate)
    interviewer_name = models.CharField(max_length=150, blank=True)
    topics_covered = models.TextField(blank=True)
    questions_asked = models.TextField(blank=True)
    feedback = models.TextField(blank=True)
    strengths = models.TextField(blank=True)
    weaknesses = models.TextField(blank=True)
    self_rating = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    performance_score = models.PositiveIntegerField(
        default=70,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    outcome = models.CharField(max_length=20, choices=OUTCOME_CHOICES, default=OUTCOME_PENDING)
    improvement_notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-interview_date', '-created_at']

    def __str__(self):
        return f"{self.get_interview_type_display()} ({self.interview_date})"


class Resume(TimeStampedModel):
    """Student resume versions."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resumes',
    )
    version_name = models.CharField(max_length=150)
    version_number = models.PositiveIntegerField(default=1)
    file = models.FileField(
        upload_to='resumes/%Y/%m/',
        validators=[validate_pdf_file],
    )
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-is_active', '-version_number', '-created_at']

    @property
    def readiness_percentage(self):
        checklist = getattr(self, 'checklist', None)
        checks = [bool(self.file)]
        if checklist:
            checks.extend([
                checklist.contact_ready,
                checklist.education_ready,
                checklist.skills_ready,
                checklist.project_docs_ready,
                checklist.internship_ready,
                checklist.certifications_ready,
                checklist.achievements_ready,
                checklist.github_ready,
                checklist.linkedin_ready,
            ])
        else:
            checks.extend([False] * 9)
        return int(round((sum(1 for c in checks if c) / len(checks)) * 100))

    @property
    def filename(self):
        return os.path.basename(self.file.name) if self.file else ''

    def __str__(self):
        return f"{self.version_name} (v{self.version_number})"


class ResumeChecklist(TimeStampedModel):
    """Normalized 9-point readiness checklist associated with a resume version."""

    resume = models.OneToOneField(
        Resume,
        on_delete=models.CASCADE,
        related_name='checklist',
    )
    contact_ready = models.BooleanField(default=False, verbose_name='Contact Details')
    education_ready = models.BooleanField(default=False, verbose_name='Education Section')
    skills_ready = models.BooleanField(default=False, verbose_name='Technical Skills')
    project_docs_ready = models.BooleanField(default=False, verbose_name='Projects Highlighted')
    internship_ready = models.BooleanField(default=False, verbose_name='Internship Experience')
    certifications_ready = models.BooleanField(default=False, verbose_name='Certifications')
    achievements_ready = models.BooleanField(default=False, verbose_name='Achievements')
    github_ready = models.BooleanField(default=False, verbose_name='GitHub Profile')
    linkedin_ready = models.BooleanField(default=False, verbose_name='LinkedIn Profile')

    def __str__(self):
        return f"Checklist for {self.resume}"
