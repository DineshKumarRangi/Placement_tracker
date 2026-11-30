from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import StudentProfile, User
from core.services import calculate_readiness_score, calculate_study_streak
from planner.models import StudyTask
from preparation.models import Problem


class DashboardTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='dash_stud', email='dash@test.com', password='Password123!'
        )
        StudentProfile.objects.create(user=self.student, weekly_study_hours_target=10)

    def test_readiness_and_streak_calculations(self):
        today = timezone.localdate()
        Problem.objects.create(
            student=self.student,
            title='P1',
            url='https://leetcode.com/problems/p1/',
            difficulty=Problem.DIFFICULTY_MEDIUM,
            status=Problem.STATUS_SOLVED,
            date_solved=today,
        )
        StudyTask.objects.create(
            student=self.student,
            title='Study OS',
            task_date=today - timedelta(days=1),
            duration_minutes=120,
            is_completed=True,
        )
        StudyTask.objects.create(
            student=self.student,
            title='Study DSA',
            task_date=today,
            duration_minutes=120,
            is_completed=True,
        )
        streak = calculate_study_streak(self.student)
        self.assertEqual(streak, 2)

        readiness = calculate_readiness_score(self.student)
        self.assertGreater(readiness['total_score'], 0)
        self.assertEqual(readiness['dsa_score'], 2)

    def test_dashboard_renders_with_real_stats(self):
        self.client.login(username='dash_stud', password='Password123!')
        res = self.client.get(reverse('dashboard:student_home'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Overall Placement Readiness')
