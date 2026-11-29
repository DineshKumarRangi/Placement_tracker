from django.contrib import admin

from interviews.models import MockInterview, Resume, ResumeChecklist

admin.site.register(MockInterview)
admin.site.register(Resume)
admin.site.register(ResumeChecklist)
