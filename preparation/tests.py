from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from preparation.models import AptitudeCategory, AptitudeLog, Problem, RevisionRecord, SQLQuestion, SubjectProgress, Topic


class PreparationTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='prep_stud', email='prep@test.com', password='Password123!'
        )
        self.dsa_topic = Topic.objects.create(name='DP', category=Topic.CATEGORY_DSA)
        self.os_topic = Topic.objects.create(
            name='Paging', category=Topic.CATEGORY_SUBJECT, parent_subject=Topic.SUBJECT_OS
        )
        self.apt_cat = AptitudeCategory.objects.create(name='Quant')

    def test_subject_progress_and_weak_topic(self):
        self.client.login(username='prep_stud', password='Password123!')
        self.client.post(
            reverse('preparation:subject_update', args=[self.os_topic.pk]),
            {'status': SubjectProgress.STATUS_IN_PROGRESS, 'confidence_rating': 2, 'notes': 'Review TLB'},
        )
        sp = SubjectProgress.objects.get(student=self.student, topic=self.os_topic)
        self.assertTrue(sp.is_weak_topic)

    def test_aptitude_validation_and_sorting_pagination(self):
        log = AptitudeLog(
            student=self.student,
            category=self.apt_cat,
            test_name='Bad Test',
            total_questions=10,
            correct_answers=12,
            time_taken_minutes=10,
        )
        with self.assertRaises(ValidationError):
            log.clean()

        Problem.objects.create(
            student=self.student,
            title='Alpha',
            url='https://leetcode.com/problems/alpha/',
            topic=self.dsa_topic,
            status=Problem.STATUS_SOLVED,
        )
        self.client.login(username='prep_stud', password='Password123!')
        res = self.client.get(reverse('preparation:problem_list') + '?sort=title')
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Alpha')

    def test_sql_question_and_revision_crud(self):
        self.client.login(username='prep_stud', password='Password123!')
        res = self.client.post(
            reverse('preparation:sql_list'),
            {
                'title': 'Second Highest Salary',
                'topic': SQLQuestion.TOPIC_SUBQUERIES,
                'difficulty': Problem.DIFFICULTY_MEDIUM,
                'status': Problem.STATUS_SOLVED,
                'query_notes': 'SELECT MAX(salary)...',
            },
        )
        self.assertEqual(res.status_code, 302)
        sq = SQLQuestion.objects.get(student=self.student, title='Second Highest Salary')
        self.assertIsNotNone(sq.date_solved)

        self.client.post(reverse('preparation:sql_toggle_revision', args=[sq.pk]))
        sq.refresh_from_db()
        self.assertTrue(sq.needs_revision)

        res = self.client.post(
            reverse('preparation:weak_topics'),
            {
                'item_type': RevisionRecord.ITEM_SQL,
                'title': 'Window Functions',
                'revised_at': '2026-11-30',
                'notes': 'Reviewed DENSE_RANK',
            },
        )
        self.assertEqual(res.status_code, 302)
        self.assertEqual(RevisionRecord.objects.filter(student=self.student).count(), 1)
