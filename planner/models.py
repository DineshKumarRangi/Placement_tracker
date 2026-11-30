from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from core.models import TimeStampedModel


class StudyTask(TimeStampedModel):
    """Daily/weekly study task in the student's study planner."""

    CATEGORY_DSA = 'dsa'
    CATEGORY_SUBJECTS = 'subjects'
    CATEGORY_APTITUDE = 'aptitude'
    CATEGORY_INTERVIEW = 'interview'
    CATEGORY_RESUME = 'resume'
    CATEGORY_APPLICATIONS = 'applications'
    CATEGORY_OTHER = 'other'
    CATEGORY_CHOICES = [
        (CATEGORY_DSA, 'DSA & Coding'),
        (CATEGORY_SUBJECTS, 'Core CS Subjects'),
        (CATEGORY_APTITUDE, 'Aptitude Practice'),
        (CATEGORY_INTERVIEW, 'Mock Interview Prep'),
        (CATEGORY_RESUME, 'Resume & Projects'),
        (CATEGORY_APPLICATIONS, 'Company Applications'),
        (CATEGORY_OTHER, 'Other'),
    ]

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
    ]

    RECURRENCE_NONE = 'none'
    RECURRENCE_DAILY = 'daily'
    RECURRENCE_WEEKLY = 'weekly'
    RECURRENCE_CHOICES = [
        (RECURRENCE_NONE, 'One-time'),
        (RECURRENCE_DAILY, 'Daily'),
        (RECURRENCE_WEEKLY, 'Weekly'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='study_tasks',
    )
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_DSA)
    task_date = models.DateField(default=timezone.localdate)
    duration_minutes = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(5), MaxValueValidator(720)],
    )
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    recurrence = models.CharField(max_length=10, choices=RECURRENCE_CHOICES, default=RECURRENCE_NONE)
    is_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['task_date', 'is_completed', '-priority', 'created_at']
        indexes = [
            models.Index(fields=['student', 'task_date']),
        ]

    @property
    def duration_hours(self):
        return round(self.duration_minutes / 60.0, 2)

    def __str__(self):
        return f"{self.title} ({self.task_date})"


class StudySession(TimeStampedModel):
    """Focused study session with start/end time and topic tracking."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='study_sessions',
    )
    subject = models.CharField(max_length=100)
    topic = models.CharField(max_length=200)
    session_date = models.DateField(default=timezone.localdate)
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    duration_minutes = models.PositiveIntegerField(
        default=45,
        validators=[MinValueValidator(5), MaxValueValidator(720)],
    )
    notes = models.TextField(blank=True)
    is_completed = models.BooleanField(default=True)

    class Meta:
        ordering = ['-session_date', '-created_at']
        indexes = [models.Index(fields=['student', 'session_date'])]

    def __str__(self):
        return f"{self.subject}: {self.topic} ({self.duration_minutes}m)"
