from django.contrib import admin
from .models import Task, Problem, Application
admin.site.register([Task, Problem, Application])
