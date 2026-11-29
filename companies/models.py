from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Company(TimeStampedModel):
    """Company placement drive or target company."""

    name = models.CharField(max_length=200)
    job_role = models.CharField(max_length=200)
    package_ctc = models.CharField(
        max_length=100,
        blank=True,
        help_text='e.g. 12 LPA or 18-22 LPA',
    )
    location = models.CharField(max_length=150, blank=True)
    application_deadline = models.DateField(null=True, blank=True)
    drive_date = models.DateField(null=True, blank=True)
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
    STATUS_SHORTLISTED = 'shortlisted'
    STATUS_IN_PROCESS = 'in_process'
    STATUS_OFFERED = 'offered'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = [
        (STATUS_INTERESTED, 'Interested'),
        (STATUS_APPLIED, 'Applied'),
        (STATUS_SHORTLISTED, 'Shortlisted'),
        (STATUS_IN_PROCESS, 'In Process'),
        (STATUS_OFFERED, 'Offered'),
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
