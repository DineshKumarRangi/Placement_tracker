from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from companies.models import Application, Company, InterviewRound


class CompaniesTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='comp_stud', email='comp@test.com', password='Password123!'
        )

    def test_application_status_and_rounds_crud(self):
        self.client.login(username='comp_stud', password='Password123!')
        self.client.post(
            reverse('companies:application_list'),
            {
                'name': 'Stripe',
                'job_role': 'Backend Intern',
                'package_ctc': '25 LPA',
                'status': Application.STATUS_INTERESTED,
            },
        )
        app = Application.objects.get(student=self.student, company__name='Stripe')

        self.client.post(
            reverse('companies:application_status', args=[app.pk]),
            {'status': Application.STATUS_SHORTLISTED},
        )
        app.refresh_from_db()
        self.assertEqual(app.status, Application.STATUS_SHORTLISTED)

        self.client.post(
            reverse('companies:application_detail', args=[app.pk]),
            {
                'add_round': '1',
                'round_type': InterviewRound.TYPE_OA,
                'result': InterviewRound.RESULT_CLEARED,
                'notes': '2/2 coding questions solved',
            },
        )
        self.assertEqual(app.rounds.count(), 1)
        self.assertTrue(app.stage_history.filter(to_stage=Application.STATUS_OA).exists())
