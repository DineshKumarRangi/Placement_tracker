import shutil
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from interviews.models import MockInterview, Resume, ResumeChecklist

TEST_MEDIA_ROOT = Path(settings.BASE_DIR) / 'test_media_tmp'


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class InterviewsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        if TEST_MEDIA_ROOT.exists():
            shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)
    def setUp(self):
        self.student = User.objects.create_user(
            username='int_stud', email='int@test.com', password='Password123!'
        )
        self.other = User.objects.create_user(
            username='int_other', email='int2@test.com', password='Password123!'
        )

    def test_mock_interview_crud(self):
        self.client.login(username='int_stud', password='Password123!')
        self.client.post(
            reverse('interviews:mock_list'),
            {
                'company_name': 'Atlassian',
                'interview_type': MockInterview.TYPE_MANAGERIAL,
                'interview_date': '2026-11-30',
                'interviewer_name': 'Tech Lead',
                'self_rating': 4,
                'performance_score': 82,
                'outcome': MockInterview.OUTCOME_PASSED,
            },
        )
        self.assertEqual(MockInterview.objects.filter(student=self.student).count(), 1)

    def test_resume_pdf_validation_checklist_and_download_isolation(self):
        self.client.login(username='int_stud', password='Password123!')

        # Reject non-PDF
        bad_file = SimpleUploadedFile('resume.txt', b'hello', content_type='text/plain')
        self.client.post(
            reverse('interviews:resume_list'),
            {'version_name': 'Bad CV', 'version_number': 1, 'file': bad_file, 'is_active': True},
        )
        self.assertEqual(Resume.objects.filter(student=self.student).count(), 0)

        # Accept PDF and create ResumeChecklist
        pdf_file = SimpleUploadedFile('resume.pdf', b'%PDF-1.4 test', content_type='application/pdf')
        self.client.post(
            reverse('interviews:resume_list'),
            {
                'version_name': 'SDE CV',
                'version_number': 1,
                'file': pdf_file,
                'is_active': True,
                'project_docs_ready': True,
                'github_ready': True,
            },
        )
        resume = Resume.objects.get(student=self.student, version_name='SDE CV')
        self.assertTrue(ResumeChecklist.objects.filter(resume=resume).exists())
        self.assertEqual(resume.readiness_percentage, 30)

        # Other student cannot download
        self.client.logout()
        self.client.login(username='int_other', password='Password123!')
        res = self.client.get(reverse('interviews:resume_download', args=[resume.pk]))
        self.assertEqual(res.status_code, 404)
