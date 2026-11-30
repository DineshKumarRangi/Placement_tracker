from django.contrib import admin

from companies.models import Application, ApplicationStageHistory, Company, InterviewRound


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'job_role', 'package_ctc', 'location', 'application_deadline', 'is_official_drive')
    list_filter = ('is_official_drive',)
    search_fields = ('name', 'job_role')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'company', 'status', 'applied_date', 'updated_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'company__name')


@admin.register(ApplicationStageHistory)
class ApplicationStageHistoryAdmin(admin.ModelAdmin):
    list_display = ('application', 'from_stage', 'to_stage', 'created_at')
    list_filter = ('to_stage',)


@admin.register(InterviewRound)
class InterviewRoundAdmin(admin.ModelAdmin):
    list_display = ('application', 'round_type', 'round_date', 'result')
    list_filter = ('round_type', 'result')
