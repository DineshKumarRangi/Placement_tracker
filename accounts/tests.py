from django.test import TestCase
from django.urls import reverse

from accounts.models import Goal, Project, StudentProfile, User


class AccountsTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            username='acc_student',
            email='acc@test.com',
            password='Password123!',
            role=User.ROLE_STUDENT,
        )
        StudentProfile.objects.create(user=self.student, branch='CSE', graduation_year=2027)

    def test_registration_creates_student_only(self):
        res = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'new_stud',
                'first_name': 'New',
                'last_name': 'Student',
                'email': 'newstud@test.com',
                'college': 'NIT',
                'branch': 'ECE',
                'graduation_year': 2027,
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
        )
        self.assertEqual(res.status_code, 302)
        user = User.objects.get(username='new_stud')
        self.assertEqual(user.role, User.ROLE_STUDENT)
        self.assertFalse(user.is_admin_role)
        self.assertTrue(hasattr(user, 'student_profile'))

    def test_goal_crud_and_completion_sync(self):
        self.client.login(username='acc_student', password='Password123!')
        self.client.post(
            reverse('accounts:goals'),
            {'title': 'Finish Graphs', 'priority': 'high', 'completion_percentage': 100},
        )
        goal = Goal.objects.get(student=self.student, title='Finish Graphs')
        self.assertTrue(goal.is_completed)

        self.client.post(reverse('accounts:goal_delete', args=[goal.pk]))
        self.assertFalse(Goal.objects.filter(pk=goal.pk).exists())

    def test_password_reset_page_loads(self):
        res = self.client.get(reverse('accounts:password_reset'))
        self.assertEqual(res.status_code, 200)

    def test_project_crud_and_profile_completion(self):
        self.client.login(username='acc_student', password='Password123!')
        res = self.client.post(
            reverse('accounts:projects'),
            {
                'title': 'PrepTrack Platform',
                'tech_stack': 'Django, SQLite, Tailwind',
                'description': 'Smart placement preparation tracker',
            },
        )
        self.assertEqual(res.status_code, 302)
        proj = Project.objects.get(student=self.student, title='PrepTrack Platform')
        self.client.post(reverse('accounts:project_delete', args=[proj.pk]))
        self.assertFalse(Project.objects.filter(pk=proj.pk).exists())
        self.assertGreater(self.student.student_profile.completion_percentage, 0)
