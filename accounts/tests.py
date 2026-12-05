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


class ProfileTests(TestCase):  # Challenge A
    def setUp(self):
        Group.objects.get_or_create(name='Student')
        self.user = CustomUser.objects.create_user('amy', email='amy@example.com', password='pass12345',
                                                   student_id='6700000002', faculty='Engineering')
        self.user.groups.add(Group.objects.get(name='Student'))

    def test_guest_is_redirected_to_login(self):
        r = self.client.get(reverse('profile'))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('profile')}")

    def test_profile_shows_user_fields_and_role(self):
        self.client.force_login(self.user)
        r = self.client.get(reverse('profile'))
        for text in ('amy', 'amy@example.com', '6700000002', 'Engineering', 'Student'):
            self.assertContains(r, text)


class RegisterTests(TestCase):  # Challenge B
    def test_register_creates_student_and_logs_in(self):
        r = self.client.post(reverse('register'), {
            'username': 'newbie', 'first_name': 'New', 'last_name': 'Student', 'email': 'new@example.com',
            'student_id': '6700000003', 'faculty': 'Business', 'password1': 'Str0ng-pass-99', 'password2': 'Str0ng-pass-99',
        })
        self.assertRedirects(r, reverse('dashboard'))
        user = CustomUser.objects.get(username='newbie')
        self.assertEqual((user.student_id, user.faculty), ('6700000003', 'Business'))
        self.assertTrue(user.groups.filter(name='Student').exists())
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)
        self.client.logout()
        self.assertTrue(self.client.login(username='newbie', password='Str0ng-pass-99'))

    def test_student_id_is_required(self):
        r = self.client.post(reverse('register'), {
            'username': 'x', 'first_name': 'X', 'last_name': 'Y', 'email': 'x@example.com',
            'student_id': '', 'faculty': 'Business', 'password1': 'Str0ng-pass-99', 'password2': 'Str0ng-pass-99',
        })
        self.assertEqual(r.status_code, 200)
        self.assertFalse(CustomUser.objects.filter(username='x').exists())
