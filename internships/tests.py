from datetime import date

from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase, force_authenticate

from accounts.models import CustomUser

from .models import InternshipRequest
from .views_apiview import InternshipRequestListAPIView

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


class InternshipAPITests(APITestCase):  # Lab 06
    LIST = '/api/v1/internships/'
    PAYLOAD = {'company_name': 'Agoda', 'position': 'Backend Intern',
               'start_date': '2027-06-01', 'end_date': '2027-08-31'}

    @classmethod
    def setUpTestData(cls):
        g = {n: Group.objects.get_or_create(name=n)[0] for n in ('Student', 'Lecturer', 'Admin')}
        cls.student = CustomUser.objects.create_user('stu', password='pass12345', email='stu@example.com', faculty='DTI')
        cls.student.groups.add(g['Student'])
        cls.other = CustomUser.objects.create_user('stu2', password='pass12345', faculty='DTI')
        cls.other.groups.add(g['Student'])
        cls.lecturer = CustomUser.objects.create_user('lec', password='pass12345', faculty='DTI')
        cls.lecturer.groups.add(g['Lecturer'])

    def setUp(self):
        self.client.force_authenticate(self.student)

    def make(self, student=None, **kw):
        return InternshipRequest.objects.create(student=student or self.student, company_name='Agoda',
                                                position='QA Intern', **{**DATES, **kw})

    def detail(self, item):
        return f'{self.LIST}{item.pk}/'

    def test_guest_is_refused(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.LIST).status_code, status.HTTP_403_FORBIDDEN)

    def test_list_is_empty_at_first(self):
        r = self.client.get(self.LIST)
        self.assertEqual((r.status_code, r.json()), (status.HTTP_200_OK, []))

    def test_post_creates_request_for_logged_in_user(self):
        r = self.client.post(self.LIST, self.PAYLOAD, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        item = InternshipRequest.objects.get()
        self.assertEqual((item.student, item.status), (self.student, 'PENDING'))
        self.assertEqual(r.json()['student_username'], 'stu')

    def test_post_cannot_set_status_or_student(self):
        r = self.client.post(self.LIST, {**self.PAYLOAD, 'status': 'APPROVED', 'student': self.other.pk}, format='json')
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        item = InternshipRequest.objects.get()
        self.assertEqual((item.student, item.status), (self.student, 'PENDING'))

    def test_post_missing_fields_gives_400(self):
        r = self.client.post(self.LIST, {'company_name': 'Agoda'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('position', r.json())

    def test_get_detail_and_404(self):
        item = self.make()
        self.assertEqual(self.client.get(self.detail(item)).json()['company_name'], 'Agoda')
        self.assertEqual(self.client.get(f'{self.LIST}999/').status_code, status.HTTP_404_NOT_FOUND)

    def test_put_and_patch_update(self):
        item = self.make()
        r = self.client.put(self.detail(item), {**self.PAYLOAD, 'company_name': 'LINE MAN Wongnai'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        r = self.client.patch(self.detail(item), {'position': 'Data Intern'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        item.refresh_from_db()
        self.assertEqual((item.company_name, item.position), ('LINE MAN Wongnai', 'Data Intern'))

    def test_delete_gives_204(self):
        item = self.make()
        self.assertEqual(self.client.delete(self.detail(item)).status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(InternshipRequest.objects.exists())

    def test_student_only_sees_own_requests(self):
        self.make()
        theirs = self.make(student=self.other)
        self.assertEqual(len(self.client.get(self.LIST).json()), 1)
        self.assertEqual(self.client.get(self.detail(theirs)).status_code, status.HTTP_404_NOT_FOUND)

    def test_lecturer_can_read_but_not_change(self):
        item = self.make()
        self.client.force_authenticate(self.lecturer)
        self.assertEqual(self.client.get(self.detail(item)).status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.delete(self.detail(item)).status_code, status.HTTP_403_FORBIDDEN)

    # Challenge A: nested student instead of the raw id
    def test_student_is_nested(self):
        r = self.client.post(self.LIST, self.PAYLOAD, format='json')
        self.assertEqual(r.json()['student'], {'username': 'stu', 'email': 'stu@example.com', 'role': 'Student'})

    # Challenge B: ?status= filter
    def test_filter_by_status(self):
        self.make()
        self.make(status='APPROVED')
        r = self.client.get(self.LIST, {'status': 'APPROVED'})
        self.assertEqual([i['status'] for i in r.json()], ['APPROVED'])
        self.assertEqual(len(self.client.get(self.LIST, {'status': 'approved'}).json()), 1)
        self.assertEqual(len(self.client.get(self.LIST, {'status': 'REJECTED'}).json()), 0)
        self.assertEqual(len(self.client.get(self.LIST).json()), 2)

    # Challenge C: start_date must be before end_date
    def test_dates_are_validated(self):
        for end in ('2027-06-01', '2027-05-01'):  # same day, and earlier
            r = self.client.post(self.LIST, {**self.PAYLOAD, 'end_date': end}, format='json')
            self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn('end_date', r.json())
        self.assertFalse(InternshipRequest.objects.exists())
        item = self.make()
        r = self.client.patch(self.detail(item), {'start_date': '2027-09-15'}, format='json')
        self.assertEqual(r.status_code, status.HTTP_400_BAD_REQUEST)

    # Part 3: the hand-written APIView gives the same answers
    def test_apiview_get_and_post(self):
        factory, view = APIRequestFactory(), InternshipRequestListAPIView.as_view()
        req = factory.post('/x/', self.PAYLOAD, format='json')
        force_authenticate(req, self.student)
        self.assertEqual(view(req).status_code, status.HTTP_201_CREATED)
        req = factory.post('/x/', {}, format='json')
        force_authenticate(req, self.student)
        self.assertEqual(view(req).status_code, status.HTTP_400_BAD_REQUEST)
        req = factory.get('/x/')
        force_authenticate(req, self.student)
        r = view(req)
        self.assertEqual((r.status_code, len(r.data)), (status.HTTP_200_OK, 1))
