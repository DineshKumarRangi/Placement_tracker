from django.test import TestCase
from django.urls import reverse

from accounts.models import StudentProfile, User


class ResourcesAdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='res_admin', email='resadmin@test.com', password='Password123!'
        )
        self.student = User.objects.create_user(
            username='res_stud', email='resstud@test.com', password='Password123!'
        )
        StudentProfile.objects.create(user=self.student, branch='CSE', graduation_year=2027)

    def test_admin_toggle_student_and_settings_create_admin(self):
        self.client.login(username='res_admin', password='Password123!')

        # Toggle student active status
        self.client.post(reverse('resources:admin_student_toggle', args=[self.student.pk]))
        self.student.refresh_from_db()
        self.assertFalse(self.student.is_active)

        # Provision new admin via Admin Settings
        self.client.post(
            reverse('resources:admin_settings'),
            {
                'create_admin': '1',
                'new_username': 'officer2',
                'new_email': 'officer2@test.com',
                'new_password': 'StrongPassword123!',
            },
        )
        officer = User.objects.get(username='officer2')
        self.assertTrue(officer.is_admin_role)

        # Admin CSV report export
        res = self.client.get(reverse('resources:admin_reports') + '?export=csv')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res['Content-Type'], 'text/csv')
