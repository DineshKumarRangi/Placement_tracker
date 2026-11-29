from django.contrib import admin

from preparation.models import (
    AptitudeCategory,
    AptitudeLog,
    CuratedProblem,
    Problem,
    SubjectProgress,
    Topic,
)

admin.site.register(Topic)
admin.site.register(AptitudeCategory)
admin.site.register(Problem)
admin.site.register(CuratedProblem)
admin.site.register(SubjectProgress)
admin.site.register(AptitudeLog)
