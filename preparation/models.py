from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from core.models import TimeStampedModel


class Topic(TimeStampedModel):
    """Topics for DSA problems and Core CS subjects."""

    CATEGORY_DSA = 'dsa'
    CATEGORY_SUBJECT = 'subject'
    CATEGORY_CHOICES = [
        (CATEGORY_DSA, 'DSA'),
        (CATEGORY_SUBJECT, 'Core Subject'),
    ]

    SUBJECT_OS = 'os'
    SUBJECT_DBMS = 'dbms'
    SUBJECT_CN = 'cn'
    SUBJECT_OOP = 'oop'
    SUBJECT_SE = 'se'
    SUBJECT_SD = 'system_design'
    SUBJECT_CHOICES = [
        (SUBJECT_OS, 'Operating Systems'),
        (SUBJECT_DBMS, 'DBMS'),
        (SUBJECT_CN, 'Computer Networks'),
        (SUBJECT_OOP, 'Object-Oriented Programming'),
        (SUBJECT_SE, 'Software Engineering'),
        (SUBJECT_SD, 'System Design'),
    ]

    name = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default=CATEGORY_DSA)
    parent_subject = models.CharField(
        max_length=30,
        choices=SUBJECT_CHOICES,
        blank=True,
        help_text='Required when category is Core Subject',
    )
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['category', 'parent_subject', 'order', 'name']
        constraints = [
            models.UniqueConstraint(
                fields=['name', 'category', 'parent_subject'],
                name='unique_topic_per_category_subject',
            )
        ]

    def clean(self):
        if self.category == self.CATEGORY_SUBJECT and not self.parent_subject:
            raise ValidationError('Core Subject topics must specify a parent subject.')
        if self.category == self.CATEGORY_DSA:
            self.parent_subject = ''

    def __str__(self):
        if self.category == self.CATEGORY_SUBJECT and self.parent_subject:
            return f"{self.get_parent_subject_display()} - {self.name}"
        return self.name


class AptitudeCategory(TimeStampedModel):
    """Manageable aptitude categories (Quant, Logical, Verbal, DI, etc.)."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Aptitude Categories'
        ordering = ['order', 'name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Problem(TimeStampedModel):
    """DSA / coding problem tracked by a student."""

    PLATFORM_LEETCODE = 'leetcode'
    PLATFORM_GFG = 'gfg'
    PLATFORM_CODEFORCES = 'codeforces'
    PLATFORM_HACKERRANK = 'hackerrank'
    PLATFORM_OTHER = 'other'
    PLATFORM_CHOICES = [
        (PLATFORM_LEETCODE, 'LeetCode'),
        (PLATFORM_GFG, 'GeeksforGeeks'),
        (PLATFORM_CODEFORCES, 'Codeforces'),
        (PLATFORM_HACKERRANK, 'HackerRank'),
        (PLATFORM_OTHER, 'Other'),
    ]

    DIFFICULTY_EASY = 'easy'
    DIFFICULTY_MEDIUM = 'medium'
    DIFFICULTY_HARD = 'hard'
    DIFFICULTY_CHOICES = [
        (DIFFICULTY_EASY, 'Easy'),
        (DIFFICULTY_MEDIUM, 'Medium'),
        (DIFFICULTY_HARD, 'Hard'),
    ]

    STATUS_TODO = 'todo'
    STATUS_ATTEMPTED = 'attempted'
    STATUS_SOLVED = 'solved'
    STATUS_REVISION = 'needs_revision'
    STATUS_CHOICES = [
        (STATUS_TODO, 'To Do'),
        (STATUS_ATTEMPTED, 'Attempted'),
        (STATUS_SOLVED, 'Solved'),
        (STATUS_REVISION, 'Needs Revision'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='problems',
    )
    title = models.CharField(max_length=250)
    url = models.URLField(max_length=500)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default=PLATFORM_LEETCODE)
    topic = models.ForeignKey(
        Topic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'category': Topic.CATEGORY_DSA},
        related_name='problems',
    )
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default=DIFFICULTY_MEDIUM)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_TODO)
    date_solved = models.DateField(null=True, blank=True)
    time_taken_minutes = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    needs_revision = models.BooleanField(default=False)

    class Meta:
        ordering = ['-updated_at', '-created_at']
        indexes = [
            models.Index(fields=['student', 'status']),
            models.Index(fields=['student', 'date_solved']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'url'],
                name='unique_problem_url_per_student',
            )
        ]

    def save(self, *args, **kwargs):
        self.url = self.url.strip()
        if self.status == self.STATUS_REVISION:
            self.needs_revision = True
        if self.status == self.STATUS_SOLVED and not self.date_solved:
            self.date_solved = timezone.localdate()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.get_difficulty_display()})"


class CuratedProblem(TimeStampedModel):
    """Admin-curated coding problems that students can import into their tracker."""

    title = models.CharField(max_length=250)
    url = models.URLField(max_length=500, unique=True)
    platform = models.CharField(
        max_length=20,
        choices=Problem.PLATFORM_CHOICES,
        default=Problem.PLATFORM_LEETCODE,
    )
    topic = models.ForeignKey(
        Topic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'category': Topic.CATEGORY_DSA},
        related_name='curated_problems',
    )
    difficulty = models.CharField(
        max_length=10,
        choices=Problem.DIFFICULTY_CHOICES,
        default=Problem.DIFFICULTY_MEDIUM,
    )
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='curated_problems',
    )

    class Meta:
        ordering = ['topic', 'difficulty', 'title']

    def __str__(self):
        return f"[Curated] {self.title}"


class SubjectProgress(TimeStampedModel):
    """Per-student progress on Core CS subject topics."""

    STATUS_NOT_STARTED = 'not_started'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_REVISED = 'revised'
    STATUS_CHOICES = [
        (STATUS_NOT_STARTED, 'Not Started'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_REVISED, 'Revised'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='subject_progress',
    )
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        limit_choices_to={'category': Topic.CATEGORY_SUBJECT},
        related_name='student_progress',
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NOT_STARTED)
    confidence_rating = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    is_weak = models.BooleanField(default=False, help_text='Manually flagged as weak topic')
    last_revised_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = 'Subject Progress'
        ordering = ['topic__parent_subject', 'topic__order', 'topic__name']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'topic'],
                name='unique_subject_topic_per_student',
            )
        ]

    @property
    def is_weak_topic(self):
        return self.is_weak or (self.confidence_rating <= 2 and self.status != self.STATUS_NOT_STARTED)

    def __str__(self):
        return f"{self.student.username} - {self.topic.name} ({self.get_status_display()})"


class AptitudeLog(TimeStampedModel):
    """Student aptitude practice test log."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='aptitude_logs',
    )
    category = models.ForeignKey(
        AptitudeCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name='logs',
    )
    test_name = models.CharField(max_length=200)
    total_questions = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    correct_answers = models.PositiveIntegerField(validators=[MinValueValidator(0)])
    time_taken_minutes = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    accuracy_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    date = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['-date', '-created_at']

    def clean(self):
        if (
            self.correct_answers is not None
            and self.total_questions is not None
            and self.correct_answers > self.total_questions
        ):
            raise ValidationError('Correct answers cannot exceed total questions.')

    def save(self, *args, **kwargs):
        if self.total_questions and self.total_questions > 0:
            self.accuracy_percentage = round((self.correct_answers / self.total_questions) * 100, 2)
        if self.score is None:
            self.score = self.correct_answers
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.test_name} - {self.accuracy_percentage}%"


class SQLQuestion(TimeStampedModel):
    """SQL preparation question and query practice tracker."""

    TOPIC_BASICS = 'basics'
    TOPIC_JOINS = 'joins'
    TOPIC_AGGREGATION = 'aggregation'
    TOPIC_SUBQUERIES = 'subqueries'
    TOPIC_WINDOW = 'window'
    TOPIC_CTE = 'cte'
    TOPIC_INDEXING = 'indexing'
    TOPIC_CHOICES = [
        (TOPIC_BASICS, 'SELECT, Filtering & Sorting'),
        (TOPIC_JOINS, 'Joins & Set Operations'),
        (TOPIC_AGGREGATION, 'GROUP BY & Aggregations'),
        (TOPIC_SUBQUERIES, 'Subqueries'),
        (TOPIC_WINDOW, 'Window Functions'),
        (TOPIC_CTE, 'CTEs & Recursive Queries'),
        (TOPIC_INDEXING, 'Indexing & Optimization'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sql_questions',
    )
    title = models.CharField(max_length=250)
    url = models.URLField(max_length=500, blank=True)
    topic = models.CharField(max_length=30, choices=TOPIC_CHOICES, default=TOPIC_JOINS)
    difficulty = models.CharField(
        max_length=10,
        choices=Problem.DIFFICULTY_CHOICES,
        default=Problem.DIFFICULTY_MEDIUM,
    )
    status = models.CharField(
        max_length=20,
        choices=Problem.STATUS_CHOICES,
        default=Problem.STATUS_TODO,
    )
    query_notes = models.TextField(blank=True, help_text='SQL query solution or optimization notes')
    needs_revision = models.BooleanField(default=False)
    date_solved = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-updated_at', '-created_at']
        indexes = [models.Index(fields=['student', 'status'])]

    def save(self, *args, **kwargs):
        if self.status == Problem.STATUS_REVISION:
            self.needs_revision = True
        if self.status == Problem.STATUS_SOLVED and not self.date_solved:
            self.date_solved = timezone.localdate()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"SQL: {self.title} ({self.get_difficulty_display()})"


class RevisionRecord(TimeStampedModel):
    """Revision history log across DSA, SQL, and Core CS topics."""

    ITEM_DSA = 'dsa'
    ITEM_SQL = 'sql'
    ITEM_SUBJECT = 'subject'
    ITEM_CHOICES = [
        (ITEM_DSA, 'DSA Problem'),
        (ITEM_SQL, 'SQL Question'),
        (ITEM_SUBJECT, 'Core CS Topic'),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='revision_records',
    )
    item_type = models.CharField(max_length=20, choices=ITEM_CHOICES, default=ITEM_SUBJECT)
    title = models.CharField(max_length=250)
    notes = models.TextField(blank=True)
    revised_at = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['-revised_at', '-created_at']

    def __str__(self):
        return f"Revised {self.title} ({self.revised_at})"
