from django.test import TestCase, Client, override_settings
from django.urls import reverse
from accounts.models import User
from academics.models import Department, Course
from students.models import Student
from teachers.models import Teacher


@override_settings(DEMO_MODE=False)
class RoleBasedAuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()

        # Create Department and Course for test fixtures
        self.department = Department.objects.create(code="CSE", name="Computer Science & Engineering")
        self.course = Course.objects.create(code="BTECH-CSE", name="B.Tech CSE", department=self.department)

        # 1. Admin User
        self.admin_user = User.objects.create_user(
            username="test_admin",
            email="admin@testcollege.edu",
            password="admin_secure_password",
            role="ADMIN",
            first_name="Master",
            last_name="Administrator"
        )

        # 2. Teacher User & Profile
        self.teacher_user = User.objects.create_user(
            username="test_teacher",
            email="teacher@testcollege.edu",
            password="teacher_secure_password",
            role="TEACHER",
            first_name="Prof",
            last_name="Teacher"
        )
        self.teacher_profile = Teacher.objects.create(
            user=self.teacher_user,
            teacher_id="TCH999",
            department=self.department,
            designation="Assistant Professor"
        )

        # 3. Student User & Profile
        self.student_user = User.objects.create_user(
            username="test_student",
            email="student@testcollege.edu",
            password="student_secure_password",
            role="STUDENT",
            first_name="John",
            last_name="Student"
        )
        self.student_profile = Student.objects.create(
            user=self.student_user,
            student_id="STU999",
            roll_number="12500124999",
            department=self.department,
            course=self.course,
            semester=5,
            status="Active"
        )

    # ==========================================
    # 1. Successful Logins with Matching Roles
    # ==========================================

    def test_admin_successful_login_with_admin_role(self):
        """Admin logs in selecting ADMIN role -> Validated and redirected to admin dashboard"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_admin',
            'password': 'admin_secure_password',
            'role': 'ADMIN'
        })
        self.assertRedirects(response, reverse('accounts:admin_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.admin_user.pk)

    def test_teacher_successful_login_with_teacher_role(self):
        """Teacher logs in selecting TEACHER role -> Validated and redirected to teacher dashboard"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_teacher',
            'password': 'teacher_secure_password',
            'role': 'TEACHER'
        })
        self.assertRedirects(response, reverse('accounts:teacher_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.teacher_user.pk)

    def test_student_successful_login_with_student_role(self):
        """Student logs in selecting STUDENT role -> Validated and redirected to student dashboard"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_student',
            'password': 'student_secure_password',
            'role': 'STUDENT'
        })
        self.assertRedirects(response, reverse('accounts:student_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.student_user.pk)

    def test_student_successful_login_with_full_name(self):
        """Student logs in using Full Name (e.g. 'John Student') -> Validated and redirected"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'John Student',
            'password': 'student_secure_password',
            'role': 'STUDENT'
        })
        self.assertRedirects(response, reverse('accounts:student_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.student_user.pk)

    # ==========================================
    # 2. Authentication Failures: Invalid Credentials
    # ==========================================

    def test_login_fails_with_incorrect_password(self):
        """Entering a wrong password must be rejected and not authenticate the user"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_student',
            'password': 'wrong_password_123',
            'role': 'STUDENT'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, "Invalid username or password")

    def test_login_fails_with_nonexistent_user(self):
        """Entering an unregistered username must be rejected"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'nonexistent_user_xyz',
            'password': 'any_password',
            'role': 'STUDENT'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    # ==========================================
    # 3. Role Mismatch Prevention Tests
    # ==========================================

    def test_student_cannot_login_as_admin(self):
        """Student enters valid credentials but selects ADMIN role -> Rejected with role mismatch"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_student',
            'password': 'student_secure_password',
            'role': 'ADMIN'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, "Role Mismatch")

    def test_teacher_cannot_login_as_student(self):
        """Teacher enters valid credentials but selects STUDENT role -> Rejected with role mismatch"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_teacher',
            'password': 'teacher_secure_password',
            'role': 'STUDENT'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, "Role Mismatch")

    def test_admin_cannot_login_as_teacher(self):
        """Admin enters valid credentials but selects TEACHER role -> Rejected with role mismatch"""
        response = self.client.post(reverse('accounts:login'), {
            'username': 'test_admin',
            'password': 'admin_secure_password',
            'role': 'TEACHER'
        })
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, "Role Mismatch")

    # ==========================================
    # 4. Unauthorized Dashboard Route Protection
    # ==========================================

    def test_unauthenticated_user_redirected_to_login(self):
        """Anonymous user trying to access dashboards is redirected to login page"""
        for url in [
            reverse('accounts:dashboard'),
            reverse('accounts:admin_dashboard'),
            reverse('accounts:teacher_dashboard'),
            reverse('accounts:student_dashboard'),
        ]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse('accounts:login'), response.url)

    def test_student_cannot_access_admin_dashboard(self):
        """Student attempting to access /dashboard/admin/ is denied by @admin_required"""
        self.client.force_login(self.student_user)
        response = self.client.get(reverse('accounts:admin_dashboard'))
        # Must be redirected away from admin dashboard
        self.assertEqual(response.status_code, 302)
        self.assertNotEqual(response.url, reverse('accounts:admin_dashboard'))

    def test_student_cannot_access_teacher_dashboard(self):
        """Student attempting to access /dashboard/teacher/ is denied by @teacher_required"""
        self.client.force_login(self.student_user)
        response = self.client.get(reverse('accounts:teacher_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertNotEqual(response.url, reverse('accounts:teacher_dashboard'))

    def test_teacher_cannot_access_admin_dashboard(self):
        """Teacher attempting to access /dashboard/admin/ is denied by @admin_required"""
        self.client.force_login(self.teacher_user)
        response = self.client.get(reverse('accounts:admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertNotEqual(response.url, reverse('accounts:admin_dashboard'))

    # ==========================================
    # 5. Session Termination & Logout
    # ==========================================

    def test_logout_terminates_session(self):
        """Logout terminates user session and redirects to login portal"""
        self.client.force_login(self.student_user)
        self.assertEqual(int(self.client.session['_auth_user_id']), self.student_user.pk)

        response = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)


@override_settings(DEMO_MODE=True)
class DemoModeTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.department = Department.objects.create(code="CSE", name="Computer Science & Engineering")
        self.course = Course.objects.create(code="BTECH-CSE", name="B.Tech CSE", department=self.department)

        self.student_user = User.objects.create_user(
            username="12500124111",
            email="mandaldebashrita@gmail.com",
            password="real_secret_password",
            role="STUDENT",
            first_name="Debashrita",
            last_name="Mandal",
        )
        self.student = Student.objects.create(
            user=self.student_user,
            student_id="STU2024001",
            roll_number="12500124111",
            college_roll_number="242054066",
            university_roll_number="12500124111",
            department=self.department,
            course=self.course,
            semester=5,
            status="Active",
        )

        self.teacher_user = User.objects.create_user(
            username="faculty_demo",
            email="faculty@bcet.edu",
            password="teacher_secret_password",
            role="TEACHER",
            first_name="Dr. Rajesh",
            last_name="Sharma",
        )
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            teacher_id="BCET-CSE-001",
            department=self.department,
            designation="Professor",
        )

    def test_demo_login_existing_student_wrong_password_succeeds(self):
        for ident in ["mandaldebashrita@gmail.com", "12500124111", "242054066", "Debashrita Mandal"]:
            self.client.logout()
            res = self.client.post(reverse('accounts:login'), {
                'username': ident,
                'password': 'completely_wrong_password',
                'role': 'STUDENT',
            })
            self.assertRedirects(res, reverse('accounts:student_dashboard'))
            self.assertEqual(int(self.client.session['_auth_user_id']), self.student_user.pk)

    def test_demo_login_existing_teacher_wrong_password_succeeds(self):
        res = self.client.post(reverse('accounts:login'), {
            'username': 'BCET-CSE-001',
            'password': 'wrong',
            'role': 'TEACHER',
        })
        self.assertRedirects(res, reverse('accounts:teacher_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.teacher_user.pk)

    def test_demo_login_unknown_identifier_creates_demo_user_idempotently(self):
        res1 = self.client.post(reverse('accounts:login'), {
            'username': 'random.visitor@example.com',
            'password': 'any',
            'role': 'STUDENT',
        })
        self.assertRedirects(res1, reverse('accounts:student_dashboard'))
        uid1 = int(self.client.session['_auth_user_id'])
        self.client.logout()

        # Logging in again with same unknown identifier reuses the created user without IntegrityError
        res2 = self.client.post(reverse('accounts:login'), {
            'username': 'random.visitor@example.com',
            'password': '',
            'role': 'STUDENT',
        })
        self.assertRedirects(res2, reverse('accounts:student_dashboard'))
        self.assertEqual(int(self.client.session['_auth_user_id']), uid1)

    def test_demo_login_empty_fields_student_and_teacher(self):
        res_stu = self.client.post(reverse('accounts:login'), {
            'username': '',
            'password': '',
            'role': 'STUDENT',
        })
        self.assertRedirects(res_stu, reverse('accounts:student_dashboard'))
        self.client.logout()

        res_tch = self.client.post(reverse('accounts:login'), {
            'username': '',
            'password': '',
            'role': 'TEACHER',
        })
        self.assertRedirects(res_tch, reverse('accounts:teacher_dashboard'))

    def test_demo_register_duplicate_student_updates_and_logs_in(self):
        initial_count = Student.objects.count()
        res = self.client.post(reverse('accounts:register'), {
            'target_role': 'STUDENT',
            'first_name': 'Debashrita Updated',
            'last_name': 'Mandal',
            'email': 'mandaldebashrita@gmail.com',
            'gender': 'Female',
            'phone': '9999999999',
            'department': self.department.id,
            'academic_year': '3rd Year',
            'semester': 6,
            'registration_year': 2024,
            'college_roll_number': '242054066',
            'university_roll_number': '12500124111',
            'password': 'newpass123',
            'confirm_password': 'newpass123',
        })
        self.assertRedirects(res, reverse('accounts:student_dashboard'))
        self.assertEqual(Student.objects.count(), initial_count)
        self.student.refresh_from_db()
        self.assertEqual(self.student.user.first_name, 'Debashrita Updated')
        self.assertEqual(self.student.semester, 6)

    def test_demo_register_duplicate_teacher_updates_and_logs_in(self):
        initial_count = Teacher.objects.count()
        res = self.client.post(reverse('accounts:register'), {
            'target_role': 'TEACHER',
            'first_name': 'Dr. Rajesh Updated',
            'last_name': 'Sharma',
            'email': 'faculty@bcet.edu',
            'department': self.department.id,
            'designation': 'Professor',
            'qualification': 'Ph.D',
            'teacher_id': 'BCET-CSE-001',
            'password': 'newpassword',
            'confirm_password': 'newpassword',
        })
        self.assertRedirects(res, reverse('accounts:teacher_dashboard'))
        self.assertEqual(Teacher.objects.count(), initial_count)
        self.teacher.refresh_from_db()
        self.assertEqual(self.teacher.user.first_name, 'Dr. Rajesh Updated')
