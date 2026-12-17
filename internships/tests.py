from datetime import date

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import CustomUser

from .models import InternshipRequest

DATES = {'start_date': date(2027, 6, 1), 'end_date': date(2027, 8, 31)}


class InternshipFlowTests(TestCase):  # Challenges C and D
    @classmethod
    def setUpTestData(cls):
        g = {n: Group.objects.get_or_create(name=n)[0] for n in ('Student', 'Lecturer', 'Admin')}
        cls.student = CustomUser.objects.create_user('stu', password='pass12345', student_id='6700000001', faculty='DTI')
        cls.student.groups.add(g['Student'])
        cls.lecturer = CustomUser.objects.create_user('lec', password='pass12345', faculty='DTI')
        cls.lecturer.groups.add(g['Lecturer'])
        cls.other_lecturer = CustomUser.objects.create_user('lec2', password='pass12345', faculty='Law')
        cls.other_lecturer.groups.add(g['Lecturer'])
        cls.admin = CustomUser.objects.create_superuser('root', 'root@example.com', 'pass12345')

    def make_request(self):
        return InternshipRequest.objects.create(student=self.student, company_name='Agoda', position='QA Intern', **DATES)

    # Challenge C: dashboard widgets per role
    def test_dashboard_widget_per_role(self):
        for user, widget, hidden in ((self.student, 'My Requests', 'Review Queue'),
                                     (self.lecturer, 'Review Queue', 'My Requests'),
                                     (self.admin, 'User Controls', 'My Requests')):
            self.client.force_login(user)
            r = self.client.get(reverse('dashboard'))
            self.assertContains(r, widget)
            self.assertNotContains(r, hidden)

    # Challenge D: students create requests
    def test_student_creates_request(self):
        self.client.force_login(self.student)
        r = self.client.post(reverse('request_create'), {'company_name': 'SCB TechX', 'position': 'Backend Intern',
                                                           'start_date': '2027-06-01', 'end_date': '2027-08-31'})
        self.assertRedirects(r, reverse('dashboard'))
        item = InternshipRequest.objects.get()
        self.assertEqual((item.student, item.status), (self.student, 'PENDING'))

    def test_lecturer_cannot_create_request(self):
        self.client.force_login(self.lecturer)
        self.assertEqual(self.client.get(reverse('request_create')).status_code, 403)

    def test_lecturer_approves_request(self):
        item = self.make_request()
        self.client.force_login(self.lecturer)
        self.client.post(reverse('request_review', args=[item.pk]), {'decision': 'approve'})
        item.refresh_from_db()
        self.assertEqual((item.status, item.reviewed_by), ('APPROVED', self.lecturer))
        self.assertIsNotNone(item.reviewed_at)

    def test_lecturer_rejects_request(self):
        item = self.make_request()
        self.client.force_login(self.lecturer)
        self.client.post(reverse('request_review', args=[item.pk]), {'decision': 'reject'})
        item.refresh_from_db()
        self.assertEqual(item.status, 'REJECTED')

    def test_student_cannot_review(self):
        item = self.make_request()
        self.client.force_login(self.student)
        r = self.client.post(reverse('request_review', args=[item.pk]), {'decision': 'approve'})
        self.assertEqual(r.status_code, 403)
        item.refresh_from_db()
        self.assertEqual(item.status, 'PENDING')

    def test_lecturer_from_other_faculty_cannot_review(self):
        item = self.make_request()
        self.client.force_login(self.other_lecturer)
        r = self.client.post(reverse('request_review', args=[item.pk]), {'decision': 'approve'})
        self.assertEqual(r.status_code, 404)

    def test_review_requires_post(self):
        item = self.make_request()
        self.client.force_login(self.lecturer)
        self.assertEqual(self.client.get(reverse('request_review', args=[item.pk])).status_code, 405)

    def test_admin_manages_all_records_in_admin(self):
        self.make_request()
        self.client.force_login(self.admin)
        r = self.client.get('/admin/internships/internshiprequest/')
        self.assertContains(r, 'Agoda')

    def test_request_form_page_renders_for_student(self):
        self.client.force_login(self.student)
        r = self.client.get(reverse('request_create'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'New internship request')
