from django.contrib import admin

from interviews.models import MockInterview, Resume, ResumeChecklist


@admin.register(MockInterview)
class MockInterviewAdmin(admin.ModelAdmin):
    list_display = ('student', 'interview_type', 'company_name', 'interview_date', 'performance_score', 'outcome')
    list_filter = ('interview_type', 'outcome')
    search_fields = ('student__username', 'company_name')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('student', 'version_name', 'version_number', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('student__username', 'version_name')


@admin.register(ResumeChecklist)
class ResumeChecklistAdmin(admin.ModelAdmin):
    list_display = ('resume', 'contact_ready', 'education_ready', 'skills_ready', 'github_ready', 'linkedin_ready')
