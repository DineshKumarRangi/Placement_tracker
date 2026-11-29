from django.conf import settings
from django.db import models


class Task(models.Model):
    CATEGORIES = [("dsa", "DSA"), ("core", "Core CS"), ("aptitude", "Aptitude"),
                  ("projects", "Projects"), ("hr", "HR / Behavioral"), ("other", "Other")]
    STATUSES = [("todo", "To do"), ("doing", "In progress"), ("done", "Done")]
    PRIORITIES = [("high", "High"), ("med", "Medium"), ("low", "Low")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORIES, default="dsa")
    status = models.CharField(max_length=10, choices=STATUSES, default="todo")
    priority = models.CharField(max_length=5, choices=PRIORITIES, default="med")
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["status", "due_date"]
        verbose_name = "task"

    def __str__(self):
        return self.title


class Problem(models.Model):
    DIFFICULTY = [("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")]
    STATUSES = [("solved", "Solved"), ("revisit", "Revisit"), ("stuck", "Stuck")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    platform = models.CharField(max_length=50, blank=True, help_text="LeetCode, GFG, Codeforces...")
    topic = models.CharField(max_length=80, blank=True, help_text="Arrays, DP, Graphs...")
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY, default="easy")
    status = models.CharField(max_length=10, choices=STATUSES, default="solved")
    link = models.URLField(blank=True)
    solved_on = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-solved_on", "-id"]
        verbose_name = "problem"

    def __str__(self):
        return self.title


class Application(models.Model):
    STATUSES = [("wishlist", "Wishlist"), ("applied", "Applied"), ("oa", "Online test"),
                ("interview", "Interview"), ("offer", "Offer"), ("rejected", "Rejected")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    company = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    status = models.CharField(max_length=10, choices=STATUSES, default="wishlist")
    date = models.DateField(null=True, blank=True, verbose_name="Date")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "application"

    def __str__(self):
        return self.company
