from django.conf import settings
from django.contrib.auth.backends import ModelBackend
from django.db import IntegrityError, transaction
from django.db.models import Q, Value
from django.db.models.functions import Concat

from accounts.models import User
from academics.models import Course, Department
from students.models import Student
from teachers.models import Teacher


class DemoAuthBackend(ModelBackend):
    """
    Universal Academic & Demo Authentication Backend.

    When settings.DEMO_MODE is True:
    - Looks up existing users by username, email, Student ID, Roll Numbers,
      Faculty ID, or Full Name without checking the password.
    - Auto-creates a demo user (and matching Student/Teacher profile) from any
      identifier (or empty input) using get_or_create so login never fails.

    When settings.DEMO_MODE is False:
    - Performs strict multi-identifier password verification and active checks.
    """

    @staticmethod
    def find_user_by_identifier(identifier, role=None):
        """Locate an existing User across all institutional identifiers."""
        clean = (identifier or '').strip()
        if not clean:
            return None

        role_upper = (role or '').upper()
        base_q = Q(username__iexact=clean) | Q(email__iexact=clean)

        # 1. Role-prioritized lookup
        if role_upper == 'STUDENT':
            stu_q = base_q | (
                Q(student_profile__roll_number__iexact=clean) |
                Q(student_profile__university_roll_number__iexact=clean) |
                Q(student_profile__college_roll_number__iexact=clean) |
                Q(student_profile__student_id__iexact=clean)
            )
            candidate = User.objects.filter(role='STUDENT').filter(stu_q).first()
            if candidate:
                return candidate
        elif role_upper == 'TEACHER':
            tch_q = base_q | Q(teacher_profile__teacher_id__iexact=clean)
            candidate = User.objects.filter(role='TEACHER').filter(tch_q).first()
            if candidate:
                return candidate
        elif role_upper == 'ADMIN':
            candidate = User.objects.filter(Q(role='ADMIN') | Q(is_superuser=True)).filter(base_q).first()
            if candidate:
                return candidate

        # 2. Cross-role exact identifier lookup
        candidate = User.objects.filter(
            base_q |
            Q(student_profile__roll_number__iexact=clean) |
            Q(student_profile__university_roll_number__iexact=clean) |
            Q(student_profile__college_roll_number__iexact=clean) |
            Q(student_profile__student_id__iexact=clean) |
            Q(teacher_profile__teacher_id__iexact=clean)
        ).first()
        if candidate:
            return candidate

        # 3. Full name lookup (e.g. "Debashrita Mandal")
        normalized_name = ' '.join(clean.split())
        if ' ' in normalized_name:
            name_qs = User.objects.annotate(
                full_name=Concat('first_name', Value(' '), 'last_name')
            ).filter(full_name__iexact=normalized_name)
            if role_upper in ('STUDENT', 'TEACHER'):
                match = name_qs.filter(role=role_upper).first()
                if match:
                    return match
            return name_qs.first()

        return None

    @staticmethod
    def ensure_demo_academics():
        """Return an existing (Department, Course) pair or create a default demo pair."""
        dept = Department.objects.filter(code__iexact='CSE').first() or Department.objects.first()
        if not dept:
            dept, _ = Department.objects.get_or_create(
                code='CSE',
                defaults={'name': 'Computer Science & Engineering', 'established_year': 2000}
            )
        course = Course.objects.filter(department=dept).first() or Course.objects.first()
        if not course:
            course, _ = Course.objects.get_or_create(
                code=f"BTECH-{dept.code}"[:20],
                defaults={
                    'name': f"B.Tech in {dept.name}",
                    'department': dept,
                    'total_semesters': 8,
                }
            )
        return dept, course

    @classmethod
    def ensure_role_profile(cls, user, typed_identifier=''):
        """Ensure a Student or Teacher profile exists so dashboards render cleanly."""
        try:
            if user.role == 'STUDENT' and not hasattr(user, 'student_profile'):
                dept, course = cls.ensure_demo_academics()
                base_roll = (typed_identifier or user.username or f"DEMO{user.id}")[:25]
                roll = base_roll
                seq = 1
                while Student.objects.filter(Q(roll_number__iexact=roll) | Q(student_id__iexact=roll)).exists():
                    roll = f"{base_roll[:18]}_{seq}"
                    seq += 1
                Student.objects.get_or_create(
                    user=user,
                    defaults={
                        'student_id': roll,
                        'roll_number': roll,
                        'college_roll_number': roll,
                        'university_roll_number': roll,
                        'academic_year': '2nd Year',
                        'registration_year': 2024,
                        'admission_year': 2024,
                        'semester': 3,
                        'department': dept,
                        'course': course,
                        'status': 'Active',
                    }
                )
            elif user.role == 'TEACHER' and not hasattr(user, 'teacher_profile'):
                dept, _ = cls.ensure_demo_academics()
                base_tid = f"DEMO-FAC-{user.id}"[:25]
                tid = base_tid
                seq = 1
                while Teacher.objects.filter(teacher_id__iexact=tid).exists():
                    tid = f"{base_tid[:18]}_{seq}"
                    seq += 1
                Teacher.objects.get_or_create(
                    user=user,
                    defaults={
                        'teacher_id': tid,
                        'department': dept,
                        'designation': 'Assistant Professor',
                        'qualification': 'M.Tech',
                        'office_room': f"{dept.code} Faculty Block",
                    }
                )
        except Exception:
            pass

    @classmethod
    def get_or_create_demo_user(cls, identifier='', password='', role='STUDENT'):
        """
        Safely resolve an existing user or create a demo user (with profile)
        for any identifier, including empty input. Never raises IntegrityError.
        """
        target_role = (role or 'STUDENT').upper()
        if target_role not in ('STUDENT', 'TEACHER', 'ADMIN'):
            target_role = 'STUDENT'

        clean_ident = (identifier or '').strip()

        # Check existing user first
        existing = cls.find_user_by_identifier(clean_ident, role=target_role)
        if existing:
            if not existing.is_active:
                existing.is_active = True
                existing.save(update_fields=['is_active'])
            cls.ensure_role_profile(existing, clean_ident)
            return existing

        # Build deterministic safe username & email for new/empty demo input
        if not clean_ident:
            raw_base = f"demo_{target_role.lower()}"
            first_name = 'Demo'
            last_name = target_role.capitalize()
            email = f"demo.{target_role.lower()}@bcetdurgapur.ac.in"
        else:
            sanitized = ''.join(ch if ch.isalnum() or ch in ('_', '.', '-') else '_' for ch in clean_ident.lower()).strip('_')
            raw_base = (sanitized or f"demo_{target_role.lower()}")[:120]
            if '@' in clean_ident:
                email = clean_ident.lower()[:254]
                name_part = clean_ident.split('@')[0].replace('.', ' ').replace('_', ' ').strip()
                parts = name_part.split() or ['Demo', target_role.capitalize()]
            else:
                email = f"{raw_base}@demo.bcet.edu"[:254]
                parts = clean_ident.split()
            first_name = (parts[0] if parts else 'Demo')[:30]
            last_name = (' '.join(parts[1:]) if len(parts) > 1 else target_role.capitalize())[:150]

        username = raw_base
        suffix = 1
        while User.objects.filter(username__iexact=username).exists():
            # If this exact demo user already exists for empty login, reuse it!
            if not clean_ident:
                existing_demo = User.objects.filter(username__iexact=username).first()
                if existing_demo:
                    if not existing_demo.is_active:
                        existing_demo.is_active = True
                        existing_demo.save(update_fields=['is_active'])
                    cls.ensure_role_profile(existing_demo, clean_ident)
                    return existing_demo
            username = f"{raw_base[:110]}_{suffix}"
            suffix += 1

        try:
            with transaction.atomic():
                user, created = User.objects.get_or_create(
                    username=username,
                    defaults={
                        'email': email,
                        'first_name': first_name,
                        'last_name': last_name,
                        'role': target_role,
                        'is_active': True,
                        'is_staff': (target_role == 'ADMIN'),
                        'is_superuser': (target_role == 'ADMIN'),
                    }
                )
                if created:
                    user.set_password(password or 'demo1234')
                    user.save()
                elif not user.is_active:
                    user.is_active = True
                    user.save(update_fields=['is_active'])
        except IntegrityError:
            user = User.objects.filter(Q(username__iexact=username) | Q(email__iexact=email)).first()
            if not user:
                user, _ = User.objects.get_or_create(
                    username=f"demo_{target_role.lower()}_fallback",
                    defaults={
                        'email': f"demo_{target_role.lower()}_fallback@bcet.edu",
                        'first_name': 'Demo',
                        'last_name': target_role.capitalize(),
                        'role': target_role,
                        'is_active': True,
                    }
                )

        cls.ensure_role_profile(user, clean_ident)
        return user

    def authenticate(self, request, username=None, password=None, role=None, **kwargs):
        is_demo = getattr(settings, 'DEMO_MODE', False)

        if is_demo:
            try:
                return self.get_or_create_demo_user(
                    identifier=username or '',
                    password=password or '',
                    role=role or 'STUDENT',
                )
            except Exception:
                return None

        # Strict mode authentication (when DEMO_MODE = False)
        if not username or not password:
            return None

        username_clean = username.strip()

        # 1. Direct username lookup
        try:
            candidate = User.objects.get(username__iexact=username_clean)
            if candidate.check_password(password) and self.user_can_authenticate(candidate):
                return candidate
        except (User.DoesNotExist, User.MultipleObjectsReturned):
            pass

        # 2. Email lookup
        if '@' in username_clean:
            try:
                candidate = User.objects.get(email__iexact=username_clean)
                if candidate.check_password(password) and self.user_can_authenticate(candidate):
                    return candidate
            except (User.DoesNotExist, User.MultipleObjectsReturned):
                pass

        # 3. Student identifiers
        student = Student.objects.filter(
            Q(student_id__iexact=username_clean) |
            Q(roll_number__iexact=username_clean) |
            Q(college_roll_number__iexact=username_clean) |
            Q(university_roll_number__iexact=username_clean)
        ).select_related('user').first()
        if student and student.user:
            candidate = student.user
            if candidate.check_password(password) and self.user_can_authenticate(candidate):
                return candidate

        # 4. Faculty / Teacher ID
        teacher = Teacher.objects.filter(
            teacher_id__iexact=username_clean
        ).select_related('user').first()
        if teacher and teacher.user:
            candidate = teacher.user
            if candidate.check_password(password) and self.user_can_authenticate(candidate):
                return candidate

        # 5. Full name lookup
        normalized_name = ' '.join(username_clean.split())
        if ' ' in normalized_name:
            name_matches = User.objects.annotate(
                full_name=Concat('first_name', Value(' '), 'last_name')
            ).filter(full_name__iexact=normalized_name)
            for candidate in name_matches:
                if candidate.check_password(password) and self.user_can_authenticate(candidate):
                    return candidate

        return None
