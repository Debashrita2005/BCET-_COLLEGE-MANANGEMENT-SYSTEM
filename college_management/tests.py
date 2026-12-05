from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.contrib.auth import get_user_model
from decimal import Decimal
from datetime import date, timedelta
from django.utils import timezone

from academics.models import Department, Course, Subject
from students.models import Student
from teachers.models import Teacher
from attendance.models import AttendanceSession, AttendanceRecord
from marks.models import Mark
from fees.models import Fee

User = get_user_model()

@override_settings(DEMO_MODE=False)
class CollegeManagementSystemTests(TestCase):
    def setUp(self):
        self.client = Client()

        # 1. Create Department & Course
        self.dept = Department.objects.create(code='CSE', name='Computer Science & Engineering', established_year=2005)
        self.course = Course.objects.create(code='BTECH-CSE', name='B.Tech CSE', department=self.dept, total_semesters=8)

        # 2. Create Admin User
        self.admin_user = User.objects.create_user(
            username='test_admin',
            email='admin@test.edu',
            password='password123',
            role='ADMIN',
            is_staff=True,
            is_superuser=True
        )

        # 3. Create Teacher User & Profile
        self.teacher_user = User.objects.create_user(
            username='test_teacher',
            email='teacher@test.edu',
            password='password123',
            role='TEACHER'
        )
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            teacher_id='TCH999',
            department=self.dept,
            designation='Assistant Professor',
            phone='9999988888'
        )

        # 4. Create Subject
        self.subject = Subject.objects.create(
            code='CS501',
            name='Database Management Systems',
            department=self.dept,
            course=self.course,
            semester=5,
            credits=4,
            teacher=self.teacher
        )

        # 5. Create Student User & Profile
        self.student_user = User.objects.create_user(
            username='test_student',
            email='student@test.edu',
            password='password123',
            role='STUDENT'
        )
        self.student = Student.objects.create(
            user=self.student_user,
            student_id='STU999',
            roll_number='12500124999',
            department=self.dept,
            course=self.course,
            semester=5,
            admission_year=2022
        )

    # Test 1: User Login
    def test_user_authentication(self):
        login_success = self.client.login(username='test_admin', password='password123')
        self.assertTrue(login_success)
        response = self.client.get(reverse('accounts:dashboard'), follow=True)
        self.assertEqual(response.status_code, 200)

    # Test 2: Role Permission Restrictions
    def test_permission_restrictions(self):
        # Student attempting to access Admin student list
        self.client.login(username='test_student', password='password123')
        response = self.client.get(reverse('students:student_list'), follow=True)
        # Should be redirected to dashboard with an error message
        self.assertEqual(response.status_code, 200)
        messages_list = [str(m) for m in response.context['messages']]
        self.assertTrue(any("Access denied" in m for m in messages_list))

        # Teacher attempting to delete department
        self.client.login(username='test_teacher', password='password123')
        response = self.client.get(reverse('academics:department_add'), follow=True)
        self.assertEqual(response.status_code, 200)
        teacher_messages = [str(m) for m in response.context['messages']]
        self.assertTrue(any("Access denied" in m for m in teacher_messages))

    # Test 3: Student Creation, Update, and Deletion
    def test_student_lifecycle(self):
        self.client.login(username='test_admin', password='password123')

        # Add new student (including blank student_id auto-generation test)
        post_data = {
            'username': 'new_stu',
            'password': 'password123',
            'confirm_password': 'password123',
            'email': 'new_stu@test.edu',
            'first_name': 'New',
            'last_name': 'Learner',
            'student_id': 'STU888',
            'roll_number': '12500124888',
            'department': self.dept.id,
            'course': self.course.id,
            'semester': 5,
            'admission_year': 2023,
            'gender': 'Male',
            'status': 'Active',
            'phone': '9888877777',
        }
        response = self.client.post(reverse('students:student_add'), post_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Student.objects.filter(student_id='STU888').exists())

        # Add student with blank student_id -> auto-generated STU<year>001
        auto_data = {
            'username': 'auto_stu',
            'password': 'password123',
            'confirm_password': 'password123',
            'email': 'auto_stu@test.edu',
            'first_name': 'Auto',
            'last_name': 'Student',
            'student_id': '',
            'roll_number': '12500124889',
            'department': self.dept.id,
            'course': self.course.id,
            'semester': 3,
            'admission_year': 2024,
            'gender': 'Female',
            'status': 'Active',
            'phone': '9888877778',
        }
        auto_res = self.client.post(reverse('students:student_add'), auto_data)
        self.assertEqual(auto_res.status_code, 302)
        self.assertTrue(Student.objects.filter(roll_number='12500124889').exists())

        # Update student
        created_student = Student.objects.get(student_id='STU888')
        edit_data = {
            'first_name': 'NewUpdated',
            'last_name': 'LearnerUpdated',
            'email': 'updated@test.edu',
            'department': self.dept.id,
            'course': self.course.id,
            'semester': 6,
            'admission_year': 2023,
            'gender': 'Male',
            'status': 'Active',
            'phone': '9888877777',
        }
        edit_res = self.client.post(reverse('students:student_edit', args=[created_student.pk]), edit_data)
        self.assertEqual(edit_res.status_code, 302)
        created_student.refresh_from_db()
        self.assertEqual(created_student.semester, 6)

        # Delete student
        del_res = self.client.post(reverse('students:student_delete', args=[created_student.pk]))
        self.assertEqual(del_res.status_code, 302)
        self.assertFalse(Student.objects.filter(student_id='STU888').exists())

    # Test 4: Teacher Registration
    def test_teacher_creation(self):
        self.client.login(username='test_admin', password='password123')
        post_data = {
            'username': 'prof_new',
            'password': 'teacher123',
            'confirm_password': 'teacher123',
            'email': 'prof_new@test.edu',
            'first_name': 'Professor',
            'last_name': 'New',
            'teacher_id': 'TCH888',
            'department': self.dept.id,
            'designation': 'Professor',
            'qualification': 'Ph.D in AI',
            'joining_date': '2024-01-01',
            'phone': '9777766666',
            'office_room': 'Room 101',
        }
        res = self.client.post(reverse('teachers:teacher_add'), post_data)
        self.assertEqual(res.status_code, 302)
        self.assertTrue(Teacher.objects.filter(teacher_id='TCH888').exists())

    # Test 5: Attendance Calculation Logic
    def test_attendance_calculation(self):
        # Create 4 sessions: 3 Present, 1 Absent = 75%
        for i in range(4):
            session = AttendanceSession.objects.create(
                subject=self.subject,
                date=date(2026, 9, 1) + timedelta(days=i),
                semester=5,
                teacher=self.teacher
            )
            status_val = 'Present' if i < 3 else 'Absent'
            AttendanceRecord.objects.create(session=session, student=self.student, status=status_val)

        total = AttendanceRecord.objects.filter(student=self.student).count()
        present = AttendanceRecord.objects.filter(student=self.student, status='Present').count()
        pct = round((present / total) * 100, 1)
        self.assertEqual(total, 4)
        self.assertEqual(present, 3)
        self.assertEqual(pct, 75.0)

    # Test 6: Marks and Grade Calculation
    def test_marks_calculation(self):
        mark = Mark.objects.create(
            student=self.student,
            subject=self.subject,
            exam_type='Mid Semester',
            semester=5,
            marks_obtained=Decimal('85.00'),
            maximum_marks=Decimal('100.00'),
            entered_by=self.teacher
        )
        self.assertEqual(mark.percentage, Decimal('85.00'))
        self.assertEqual(mark.grade, 'A')
        self.assertEqual(mark.result_status, 'Pass')

        # Test failure/backlog
        mark_fail = Mark.objects.create(
            student=self.student,
            subject=self.subject,
            exam_type='Internal',
            semester=5,
            marks_obtained=Decimal('8.00'),
            maximum_marks=Decimal('25.00'),
            entered_by=self.teacher
        )
        self.assertEqual(mark_fail.percentage, Decimal('32.00'))
        self.assertEqual(mark_fail.grade, 'F')
        self.assertEqual(mark_fail.result_status, 'Fail')

    # Test 7: Fee Calculation Logic
    def test_fee_calculation(self):
        fee = Fee.objects.create(
            student=self.student,
            academic_year='2024-2025',
            semester=5,
            total_fee=Decimal('50000.00'),
            paid_amount=Decimal('30000.00'),
            due_date=date(2026, 11, 30)
        )
        self.assertEqual(fee.due_amount, Decimal('20000.00'))
        self.assertEqual(fee.payment_status, 'Partial')

        fee.paid_amount = Decimal('50000.00')
        fee.save()
        self.assertEqual(fee.due_amount, Decimal('0.00'))
        self.assertEqual(fee.payment_status, 'Paid')

    # Test 8: Self-Registration & Duplicate Prevention + Admin Models Registered
    def test_self_registration_and_rbac_modules(self):
        from django.contrib import admin
        from django.apps import apps
        for model in apps.get_models():
            if model._meta.app_label in [
                'accounts', 'academics', 'students', 'teachers',
                'attendance', 'marks', 'assignments', 'notices', 'timetable', 'fees'
            ]:
                self.assertIn(model, admin.site._registry, f"{model} missing from Django admin")

        # Self-register new student
        reg_res = self.client.post(reverse('accounts:register'), {
            'target_role': 'STUDENT',
            'first_name': 'Aarav',
            'last_name': 'Sen',
            'email': 'aarav.sen@test.edu',
            'gender': 'Male',
            'phone': '9123456780',
            'department': self.dept.id,
            'academic_year': '2nd Year',
            'semester': 3,
            'registration_year': 2025,
            'college_roll_number': 'CSE/2025/001',
            'university_roll_number': '12500125001',
            'password': 'pass1234',
            'confirm_password': 'pass1234',
        })
        self.assertRedirects(reg_res, reverse('accounts:student_dashboard'))
        self.assertTrue(Student.objects.filter(university_roll_number='12500125001').exists())

        # Duplicate registration rejected
        self.client.logout()
        dup_res = self.client.post(reverse('accounts:register'), {
            'target_role': 'STUDENT',
            'first_name': 'Dup',
            'last_name': 'Sen',
            'email': 'aarav.sen@test.edu',
            'gender': 'Male',
            'department': self.dept.id,
            'academic_year': '2nd Year',
            'semester': 3,
            'registration_year': 2025,
            'college_roll_number': 'CSE/2025/001',
            'university_roll_number': '12500125001',
            'password': 'pass1234',
            'confirm_password': 'pass1234',
        })
        self.assertEqual(dup_res.status_code, 200)

        # Fee receipt RBAC: teacher must NOT view student fee receipt
        fee = Fee.objects.create(
            student=self.student,
            academic_year='2025-2026',
            semester=5,
            total_fee=Decimal('40000.00'),
            paid_amount=Decimal('20000.00'),
            due_date=date(2026, 12, 15)
        )
        self.client.login(username='test_teacher', password='password123')
        rcpt_res = self.client.get(reverse('fees:fee_receipt', args=[fee.pk]))
        self.assertEqual(rcpt_res.status_code, 302)

        # Student results invalid semester param must not 500
        self.client.login(username='test_student', password='password123')
        res_bad_sem = self.client.get(reverse('marks:student_results') + '?semester=invalid')
        self.assertEqual(res_bad_sem.status_code, 200)

        # Homepage renders with modals & notices cleanly
        self.client.logout()
        home_res = self.client.get(reverse('accounts:home'))
        self.assertEqual(home_res.status_code, 200)
        self.assertContains(home_res, 'id="allNoticesModal"')
        self.assertContains(home_res, 'id="deptModalCSE"')
