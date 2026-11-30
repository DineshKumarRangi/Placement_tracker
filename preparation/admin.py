from django.contrib import admin

from preparation.models import (
    AptitudeCategory,
    AptitudeLog,
    CuratedProblem,
    Problem,
    RevisionRecord,
    SQLQuestion,
    SubjectProgress,
    Topic,
)


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'parent_subject', 'order')
    list_filter = ('category', 'parent_subject')
    search_fields = ('name',)


@admin.register(AptitudeCategory)
class AptitudeCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'platform', 'difficulty', 'status', 'date_solved')
    list_filter = ('difficulty', 'status', 'platform')
    search_fields = ('title', 'student__username')


@admin.register(CuratedProblem)
class CuratedProblemAdmin(admin.ModelAdmin):
    list_display = ('title', 'platform', 'difficulty', 'topic')
    list_filter = ('difficulty', 'platform')
    search_fields = ('title',)


@admin.register(SubjectProgress)
class SubjectProgressAdmin(admin.ModelAdmin):
    list_display = ('student', 'topic', 'status', 'confidence_rating', 'is_weak')
    list_filter = ('status', 'confidence_rating', 'is_weak')
    search_fields = ('student__username', 'topic__name')


@admin.register(AptitudeLog)
class AptitudeLogAdmin(admin.ModelAdmin):
    list_display = ('test_name', 'student', 'category', 'accuracy_percentage', 'date')
    list_filter = ('category', 'date')
    search_fields = ('test_name', 'student__username')


@admin.register(SQLQuestion)
class SQLQuestionAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'topic', 'difficulty', 'status', 'needs_revision')
    list_filter = ('difficulty', 'status', 'topic', 'needs_revision')
    search_fields = ('title', 'student__username')


@admin.register(RevisionRecord)
class RevisionRecordAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'item_type', 'revised_at')
    list_filter = ('item_type', 'revised_at')
    search_fields = ('title', 'student__username')
