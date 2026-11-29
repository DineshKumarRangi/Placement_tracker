from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Resource(TimeStampedModel):
    """Curated learning resources for placement preparation."""

    CATEGORY_DSA = 'dsa'
    CATEGORY_SUBJECTS = 'core_subjects'
    CATEGORY_APTITUDE = 'aptitude'
    CATEGORY_SYSTEM_DESIGN = 'system_design'
    CATEGORY_INTERVIEW = 'interview_prep'
    CATEGORY_RESUME = 'resume'
    CATEGORY_OTHER = 'other'
    CATEGORY_CHOICES = [
        (CATEGORY_DSA, 'DSA & Algorithms'),
        (CATEGORY_SUBJECTS, 'Core CS Subjects'),
        (CATEGORY_APTITUDE, 'Aptitude & Reasoning'),
        (CATEGORY_SYSTEM_DESIGN, 'System Design'),
        (CATEGORY_INTERVIEW, 'Interview Preparation'),
        (CATEGORY_RESUME, 'Resume & Career'),
        (CATEGORY_OTHER, 'Other'),
    ]

    title = models.CharField(max_length=200)
    url = models.URLField(max_length=500)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_DSA)
    description = models.TextField(blank=True)
    is_curated = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_resources',
    )

    class Meta:
        ordering = ['category', '-created_at']

    def __str__(self):
        return f"{self.title} ({self.get_category_display()})"


class Announcement(TimeStampedModel):
    """Placement cell / admin announcements for students."""

    PRIORITY_NORMAL = 'normal'
    PRIORITY_IMPORTANT = 'important'
    PRIORITY_URGENT = 'urgent'
    PRIORITY_CHOICES = [
        (PRIORITY_NORMAL, 'Normal'),
        (PRIORITY_IMPORTANT, 'Important'),
        (PRIORITY_URGENT, 'Urgent'),
    ]

    title = models.CharField(max_length=200)
    content = models.TextField()
    priority = models.CharField(max_length=15, choices=PRIORITY_CHOICES, default=PRIORITY_NORMAL)
    target_branch = models.CharField(
        max_length=100,
        blank=True,
        help_text='Leave blank to target all branches',
    )
    target_grad_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='Leave blank to target all graduation years',
    )
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='announcements',
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_priority_display()}] {self.title}"
