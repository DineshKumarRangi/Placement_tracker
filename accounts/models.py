from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from core.models import TimeStampedModel


class User(AbstractUser):
    """Custom user model supporting Student and Admin roles."""

    ROLE_STUDENT = 'student'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_STUDENT, 'Student'),
        (ROLE_ADMIN, 'Admin'),
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_STUDENT)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.ROLE_ADMIN
        super().save(*args, **kwargs)

    @property
    def is_student(self):
        return self.role == self.ROLE_STUDENT and not self.is_superuser

    @property
    def is_admin_role(self):
        return self.role == self.ROLE_ADMIN or self.is_superuser

    @property
    def display_name(self):
        full = self.get_full_name().strip()
        return full if full else self.username

    def __str__(self):
        return f"{self.display_name} ({self.get_role_display()})"


class StudentProfile(TimeStampedModel):
    """Extended academic and placement profile for students."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    college = models.CharField(max_length=200, blank=True)
    branch = models.CharField(max_length=100, blank=True)
    graduation_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
    )
    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
    )
    technical_skills = models.TextField(
        blank=True,
        help_text='Comma-separated list of technical skills (e.g. Python, Django, SQL)',
    )
    target_job_roles = models.TextField(
        blank=True,
        help_text='Comma-separated target roles (e.g. Backend Engineer, SDE-1)',
    )
    target_companies = models.TextField(
        blank=True,
        help_text='Comma-separated target companies (e.g. Google, Atlassian, Razorpay)',
    )
    weekly_study_hours_target = models.PositiveIntegerField(
        default=20,
        validators=[MinValueValidator(1), MaxValueValidator(168)],
    )

    def skills_list(self):
        return [s.strip() for s in self.technical_skills.split(',') if s.strip()]

    def target_roles_list(self):
        return [r.strip() for r in self.target_job_roles.split(',') if r.strip()]

    def target_companies_list(self):
        return [c.strip() for c in self.target_companies.split(',') if c.strip()]

    @property
    def completion_percentage(self):
        fields = [
            bool(self.user.first_name and self.user.last_name),
            bool(self.college),
            bool(self.branch),
            bool(self.graduation_year),
            self.cgpa is not None,
            bool(self.technical_skills.strip()),
            bool(self.target_job_roles.strip()),
            bool(self.target_companies.strip()),
        ]
        return int(round((sum(1 for f in fields if f) / len(fields)) * 100))

    def __str__(self):
        return f"Profile: {self.user.display_name}"


class Project(TimeStampedModel):
    """Student project portfolio entry for placement readiness."""

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='projects',
    )
    title = models.CharField(max_length=200)
    tech_stack = models.CharField(max_length=250, blank=True, help_text='e.g. Python, Django, PostgreSQL, Tailwind')
    description = models.TextField(blank=True)
    github_url = models.URLField(max_length=500, blank=True)
    live_url = models.URLField(max_length=500, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.student.username})"


class Goal(TimeStampedModel):
    """Personal placement preparation goals tracked by a student."""

    PRIORITY_LOW = 'low'
    PRIORITY_MEDIUM = 'medium'
    PRIORITY_HIGH = 'high'
    PRIORITY_CHOICES = [
        (PRIORITY_LOW, 'Low'),
        (PRIORITY_MEDIUM, 'Medium'),
        (PRIORITY_HIGH, 'High'),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='goals',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    deadline = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default=PRIORITY_MEDIUM)
    completion_percentage = models.PositiveIntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    is_completed = models.BooleanField(default=False)

    class Meta:
        ordering = ['is_completed', 'deadline', '-created_at']

    def save(self, *args, **kwargs):
        if self.is_completed and self.completion_percentage < 100:
            self.completion_percentage = 100
        elif self.completion_percentage == 100:
            self.is_completed = True
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.completion_percentage}%)"
