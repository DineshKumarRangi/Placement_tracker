from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from preparation.models import Problem


class AnalyticsTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='ana_stud', email='ana@test.com', password='Password123!'
        )
        Problem.objects.create(
            student=self.student,
            title='Valid Parentheses',
            url='https://leetcode.com/problems/valid-parentheses/',
            status=Problem.STATUS_SOLVED,
        )

    def test_analytics_filters_and_csv_export(self):
        self.client.login(username='ana_stud', password='Password123!')
        for rng in ['7d', '30d', '90d', 'all']:
            res = self.client.get(reverse('analytics:overview') + f'?range={rng}')
            self.assertEqual(res.status_code, 200)

        csv_res = self.client.get(reverse('analytics:export_csv'))
        self.assertEqual(csv_res.status_code, 200)
        self.assertEqual(csv_res['Content-Type'], 'text/csv')
        self.assertIn(b'Valid Parentheses', csv_res.content)
