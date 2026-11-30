from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from accounts.models import Goal, Project, StudentProfile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (('Role', {'fields': ('role',)}),)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'college', 'branch', 'graduation_year', 'cgpa', 'weekly_study_hours_target')
    search_fields = ('user__username', 'user__email', 'college', 'branch')
    list_filter = ('branch', 'graduation_year')


@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'priority', 'completion_percentage', 'is_completed', 'deadline')
    list_filter = ('priority', 'is_completed')
    search_fields = ('title', 'student__username')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'student', 'tech_stack', 'github_url', 'created_at')
    search_fields = ('title', 'student__username', 'tech_stack')
