from django.test import Client, TestCase
from django.urls import reverse

from accounts.models import Goal, StudentProfile, User
from companies.models import Application, Company
from planner.models import StudyTask
from preparation.models import AptitudeCategory, AptitudeLog, Problem, Topic


class PrepTrackIntegrationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_superuser(
            username='testadmin',
            email='admin@test.com',
            password='Password123!',
        )
        self.student1 = User.objects.create_user(
            username='student1',
            email='s1@test.com',
            password='Password123!',
            first_name='Student',
            last_name='One',
            role=User.ROLE_STUDENT,
        )
        StudentProfile.objects.create(user=self.student1, branch='CSE', graduation_year=2027)

        self.student2 = User.objects.create_user(
            username='student2',
            email='s2@test.com',
            password='Password123!',
            first_name='Student',
            last_name='Two',
            role=User.ROLE_STUDENT,
        )
        StudentProfile.objects.create(user=self.student2, branch='IT', graduation_year=2027)

        self.dsa_topic = Topic.objects.create(name='Arrays', category=Topic.CATEGORY_DSA)
        self.apt_cat = AptitudeCategory.objects.create(name='Quant')

    def test_role_based_redirects_and_access_control(self):
        # Unauthenticated user redirected to login on dashboard
        res = self.client.get(reverse('dashboard:student_home'))
        self.assertEqual(res.status_code, 302)

        # Student login works and cannot access admin portal
        self.client.login(username='student1', password='Password123!')
        res = self.client.get(reverse('dashboard:student_home'))
        self.assertEqual(res.status_code, 200)

        res_admin = self.client.get(reverse('dashboard:admin_home'))
        self.assertEqual(res_admin.status_code, 302)

        # Admin login can access admin portal
        self.client.logout()
        self.client.login(username='testadmin', password='Password123!')
        res_admin_ok = self.client.get(reverse('dashboard:admin_home'))
        self.assertEqual(res_admin_ok.status_code, 200)

    def test_student_ownership_isolation(self):
        prob = Problem.objects.create(
            student=self.student1,
            title='Two Sum',
            url='https://leetcode.com/problems/two-sum/',
            topic=self.dsa_topic,
            status=Problem.STATUS_SOLVED,
        )
        self.client.login(username='student2', password='Password123!')
        res = self.client.get(reverse('preparation:problem_edit', args=[prob.pk]))
        self.assertEqual(res.status_code, 404)

    def test_duplicate_problem_url_prevented_per_student(self):
        self.client.login(username='student1', password='Password123!')
        url = 'https://leetcode.com/problems/3sum/'
        Problem.objects.create(
            student=self.student1,
            title='3Sum',
            url=url,
            topic=self.dsa_topic,
        )
        res = self.client.post(
            reverse('preparation:problem_list'),
            {
                'title': '3Sum Duplicate',
                'url': url,
                'platform': 'leetcode',
                'topic': self.dsa_topic.pk,
                'difficulty': 'medium',
                'status': 'solved',
            },
        )
        self.assertEqual(Problem.objects.filter(student=self.student1, url=url).count(), 1)
        self.assertEqual(res.status_code, 200)  # Re-renders with validation error

    def test_aptitude_accuracy_and_all_student_pages(self):
        self.client.login(username='student1', password='Password123!')
        log = AptitudeLog.objects.create(
            student=self.student1,
            category=self.apt_cat,
            test_name='Test 1',
            total_questions=20,
            correct_answers=15,
            time_taken_minutes=20,
        )
        self.assertEqual(float(log.accuracy_percentage), 75.0)

        for url_name in [
            'dashboard:student_home',
            'accounts:profile',
            'accounts:goals',
            'preparation:problem_list',
            'preparation:subject_list',
            'preparation:aptitude_list',
            'companies:application_list',
            'interviews:mock_list',
            'interviews:resume_list',
            'planner:planner',
            'analytics:overview',
            'resources:student_resources',
        ]:
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200, f'Failed on {url_name}')

    def test_all_admin_pages(self):
        self.client.login(username='testadmin', password='Password123!')
        for url_name in [
            'dashboard:admin_home',
            'resources:admin_students',
            'resources:admin_topics',
            'resources:admin_curated_problems',
            'resources:admin_companies',
            'resources:admin_resources',
            'resources:admin_announcements',
            'resources:admin_reports',
        ]:
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200, f'Failed on {url_name}')
