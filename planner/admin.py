from django.contrib import admin

from planner.models import StudySession, StudyTask


@admin.register(StudyTask)
class StudyTaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'category', 'task_date', 'priority', 'is_completed')
    list_filter = ('category', 'priority', 'is_completed', 'recurrence')
    search_fields = ('title', 'student__username')


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'topic', 'session_date', 'duration_minutes', 'is_completed')
    list_filter = ('is_completed', 'session_date')
    search_fields = ('student__username', 'subject', 'topic')
