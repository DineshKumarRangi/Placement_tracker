from datetime import timedelta

from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner.models import StudyTask
from preparation.models import Problem


class PlannerTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='plan_stud', email='plan@test.com', password='Password123!'
        )

    def test_recurring_task_creates_next_occurrence_on_complete(self):
        today = timezone.localdate()
        self.client.login(username='plan_stud', password='Password123!')
        self.client.post(
            reverse('planner:planner'),
            {
                'title': 'Daily DSA Practice',
                'category': StudyTask.CATEGORY_DSA,
                'task_date': today.isoformat(),
                'duration_minutes': 60,
                'priority': StudyTask.PRIORITY_HIGH,
                'recurrence': StudyTask.RECURRENCE_DAILY,
            },
        )
        task = StudyTask.objects.get(student=self.student, title='Daily DSA Practice')
        self.client.post(reverse('planner:task_toggle', args=[task.pk]))

        task.refresh_from_db()
        self.assertTrue(task.is_completed)
        self.assertTrue(
            StudyTask.objects.filter(
                student=self.student,
                title='Daily DSA Practice',
                task_date=today + timedelta(days=1),
                is_completed=False,
            ).exists()
        )

    def test_send_email_reminder_with_active_revision(self):
        Problem.objects.create(
            student=self.student,
            title='LRU Cache',
            url='https://leetcode.com/problems/lru-cache/',
            needs_revision=True,
        )
        self.client.login(username='plan_stud', password='Password123!')
        res = self.client.post(reverse('planner:send_reminders'))
        self.assertEqual(res.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('PrepTrack', mail.outbox[0].subject)

    def test_study_session_crud(self):
        from planner.models import StudySession
        self.client.login(username='plan_stud', password='Password123!')
        res = self.client.post(
            reverse('planner:session_list'),
            {
                'subject': 'DBMS',
                'topic': 'B+ Trees & Indexing',
                'session_date': timezone.localdate().isoformat(),
                'duration_minutes': 60,
                'is_completed': True,
            },
        )
        self.assertEqual(res.status_code, 302)
        sess = StudySession.objects.get(student=self.student, subject='DBMS')
        self.client.post(reverse('planner:session_delete', args=[sess.pk]))
        self.assertFalse(StudySession.objects.filter(pk=sess.pk).exists())
