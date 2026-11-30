from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Company(TimeStampedModel):
    """Company placement drive or target company."""

    name = models.CharField(max_length=200)
    logo_url = models.URLField(max_length=500, blank=True)
    job_role = models.CharField(max_length=200)
    package_ctc = models.CharField(
        max_length=100,
        blank=True,
        help_text='e.g. 12 LPA or 18-22 LPA',
    )
    location = models.CharField(max_length=150, blank=True)
    required_skills = models.CharField(max_length=300, blank=True, help_text='Comma-separated skills')
    application_open_date = models.DateField(null=True, blank=True)
    application_deadline = models.DateField(null=True, blank=True)
    drive_date = models.DateField(null=True, blank=True)
    min_cgpa = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    max_backlogs = models.PositiveIntegerField(null=True, blank=True, default=0)
    eligibility_criteria = models.TextField(blank=True)
    description = models.TextField(blank=True)
    is_official_drive = models.BooleanField(
        default=False,
        help_text='True when created by an administrator for all students',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_companies',
    )

    class Meta:
        verbose_name_plural = 'Companies'
        ordering = ['application_deadline', 'name']

    def __str__(self):
        return f"{self.name} — {self.job_role}"


class Application(TimeStampedModel):
    """Student's job/placement application to a company."""

    STATUS_INTERESTED = 'interested'
    STATUS_APPLIED = 'applied'
    STATUS_OA = 'oa'
    STATUS_TECHNICAL = 'technical'
    STATUS_HR = 'hr'
    STATUS_SELECTED = 'selected'
    STATUS_REJECTED = 'rejected'
    # Legacy aliases preserved for compatibility
    STATUS_SHORTLISTED = 'oa'
    STATUS_IN_PROCESS = 'technical'
    STATUS_OFFERED = 'selected'

    STATUS_CHOICES = [
        (STATUS_INTERESTED, 'Interested'),
        (STATUS_APPLIED, 'Applied'),
        (STATUS_OA, 'Online Assessment'),
        (STATUS_TECHNICAL, 'Technical Interview'),
        (STATUS_HR, 'HR Interview'),
        (STATUS_SELECTED, 'Selected'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='applications',
    )
    resume = models.ForeignKey(
        'interviews.Resume',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_INTERESTED)
    applied_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['student', 'status']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'company'],
                name='unique_application_per_student_company',
            )
        ]

    def __str__(self):
        return f"{self.student.username} -> {self.company.name} ({self.get_status_display()})"


class ApplicationStageHistory(TimeStampedModel):
    """Audit trail of stage transitions for an application."""

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='stage_history',
    )
    from_stage = models.CharField(max_length=20, blank=True)
    to_stage = models.CharField(max_length=20)
    note = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.application.company.name}: {self.from_stage} -> {self.to_stage}"


class InterviewRound(TimeStampedModel):
    """Individual interview/assessment round for a company application."""

    TYPE_OA = 'oa'
    TYPE_TECHNICAL = 'technical'
    TYPE_HR = 'hr'
    TYPE_MANAGERIAL = 'managerial'
    TYPE_CHOICES = [
        (TYPE_OA, 'Online Assessment'),
        (TYPE_TECHNICAL, 'Technical Interview'),
        (TYPE_HR, 'HR Interview'),
        (TYPE_MANAGERIAL, 'Managerial Interview'),
    ]

    RESULT_PENDING = 'pending'
    RESULT_CLEARED = 'cleared'
    RESULT_REJECTED = 'rejected'
    RESULT_CHOICES = [
        (RESULT_PENDING, 'Pending'),
        (RESULT_CLEARED, 'Cleared'),
        (RESULT_REJECTED, 'Rejected'),
    ]

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name='rounds',
    )
    round_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    round_date = models.DateField(null=True, blank=True)
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, default=RESULT_PENDING)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['round_date', 'created_at']

    def __str__(self):
        return f"{self.application.company.name} - {self.get_round_type_display()}"
