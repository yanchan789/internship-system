from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import CustomUser


class AuthAndRBACTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for name in ('Student', 'Lecturer', 'Admin'):
            Group.objects.get_or_create(name=name)
        cls.student = CustomUser.objects.create_user('stu', password='pass12345', student_id='6700000001', faculty='DTI')
        cls.student.groups.add(Group.objects.get(name='Student'))
        cls.lecturer = CustomUser.objects.create_user('lec', password='pass12345')
        cls.lecturer.groups.add(Group.objects.get(name='Lecturer'))
        cls.admin = CustomUser.objects.create_superuser('root', 'root@example.com', 'pass12345')

    def test_custom_user_model_fields(self):
        self.assertEqual(self.student.student_id, '6700000001')
        self.assertEqual(str(self.student), 'stu (User)')

    def test_dashboard_requires_login(self):
        r = self.client.get(reverse('dashboard'))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_login_success_redirects_to_dashboard(self):
        r = self.client.post(reverse('login'), {'username': 'stu', 'password': 'pass12345'})
        self.assertRedirects(r, reverse('dashboard'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_failure_shows_error(self):
        r = self.client.post(reverse('login'), {'username': 'stu', 'password': 'wrong'})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Invalid username or password.')

    def test_logout_clears_session(self):
        self.client.force_login(self.student)
        r = self.client.post(reverse('logout'))
        self.assertRedirects(r, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_student_gets_403_on_lecturer_dashboard(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse('lecturer_dashboard')).status_code, 403)

    def test_lecturer_and_superuser_can_open_lecturer_dashboard(self):
        for user in (self.lecturer, self.admin):
            self.client.force_login(user)
            self.assertEqual(self.client.get(reverse('lecturer_dashboard')).status_code, 200)
