from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from preparation.models import AptitudeCategory, AptitudeLog, Problem, SubjectProgress, Topic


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
