from django.test import TestCase, override_settings
from django.urls import reverse
from django.contrib.auth import get_user_model

from academics.models import Department
from notices.models import Notice
from students.models import Student
from teachers.models import Teacher

User = get_user_model()


@override_settings(DEMO_MODE=True)
class DemoRegistrationAndNoticeRegressionTests(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(name='Computer Science', code='CSE')

    def test_demo_student_registration_preserves_fields_with_malformed_email(self):
        response = self.client.post(reverse('accounts:register'), {
            'target_role': 'STUDENT',
            'first_name': 'Debashrita',
            'last_name': 'Mandal',
            'email': 'debashrita',  # deliberately not an email
            'phone': '9876543210',
            'university_roll_number': '10800123045',
            'college_roll_number': 'CSE2023045',
            'department': str(self.dept.pk),
            'semester': '3',
            'registration_year': '2023',
            'password': '12',
            'confirm_password': '12',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:student_dashboard'), response.url)

        student = Student.objects.filter(university_roll_number='10800123045').first()
        self.assertIsNotNone(student)
        self.assertEqual(student.user.first_name, 'Debashrita')
        self.assertEqual(student.user.last_name, 'Mandal')
        self.assertEqual(student.college_roll_number, 'CSE2023045')

    def test_demo_teacher_registration_preserves_fields_with_malformed_email(self):
        response = self.client.post(reverse('accounts:register'), {
            'target_role': 'TEACHER',
            'first_name': 'Bidisha',
            'last_name': 'Sen',
            'email': 'bidisha-not-email',
            'phone': '9876500000',
            'teacher_id': 'BCET-CSE-999',
            'department': str(self.dept.pk),
            'designation': 'Assistant Professor',
            'password': '12',
            'confirm_password': '12',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:teacher_dashboard'), response.url)

        teacher = Teacher.objects.filter(teacher_id='BCET-CSE-999').first()
        self.assertIsNotNone(teacher)
        self.assertEqual(teacher.user.first_name, 'Bidisha')
        self.assertEqual(teacher.user.last_name, 'Sen')

    def test_notice_list_and_detail_handle_null_created_by(self):
        admin_user = User.objects.create_user(
            username='notice_admin',
            email='notice_admin@bcet.edu',
            password='password123',
            role='ADMIN',
        )
        notice = Notice.objects.create(
            title='Orphaned System Circular',
            description='Notice without an assigned creator user.',
            category='Academic',
            created_by=None,
        )
        self.client.force_login(admin_user)

        list_resp = self.client.get(reverse('notices:notice_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, 'Orphaned System Circular')
        self.assertContains(list_resp, 'Administration')

        detail_resp = self.client.get(reverse('notices:notice_detail', args=[notice.pk]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'Administration')
