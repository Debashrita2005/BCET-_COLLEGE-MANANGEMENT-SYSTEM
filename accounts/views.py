from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import IntegrityError, transaction
from django.db.models import Sum, Count, Q
from decimal import Decimal
import json

from django.contrib.auth import get_user_model
from .models import User
from .backends import DemoAuthBackend
from .forms import (
    LoginForm, UserProfileForm, CustomPasswordChangeForm,
    StudentRegistrationForm, TeacherRegistrationForm, AdminRegistrationForm,
    SetPasswordForm
)
from .decorators import admin_required, teacher_required, student_required
from academics.models import Department, Course, Subject
from students.models import Student
from teachers.models import Teacher
from attendance.models import AttendanceSession, AttendanceRecord
from marks.models import Mark
from assignments.models import Assignment, AssignmentSubmission
from notices.models import Notice
from timetable.models import TimetableSlot
from fees.models import Fee

AUTH_BACKEND = 'accounts.backends.DemoAuthBackend'


def home_view(request):
    """
    Public Home / Landing Page for College Management System.
    Renders institutional branding, portal quick links, real-time notices,
    and academic departments catalog matching the official university portal design.
    """
    recent_notices = []
    all_notices = []
    try:
        from notices.models import Notice
        today = timezone.now().date()
        active_qs = Notice.objects.filter(is_active=True).filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gte=today)
        ).order_by('-published_date', '-created_at')
        all_notices = list(active_qs[:15])
        recent_notices = all_notices[:3]
    except Exception:
        recent_notices = []
        all_notices = []

    departments_list = []
    dept_map = {}
    try:
        from academics.models import Department
        departments_list = list(Department.objects.all())
        dept_map = {d.code: d for d in departments_list}
    except Exception:
        departments_list = []
        dept_map = {}

    context = {
        'notices': recent_notices,
        'all_notices': all_notices,
        'departments': departments_list[:7],
        'dept_map': dept_map,
    }
    return render(request, 'home.html', context)


def _redirect_for_user(request, user):
    """Redirect authenticated user to next_url or their role-specific dashboard."""
    role_display = "Administrator" if user.is_admin else ("Faculty" if user.is_teacher else "Student")
    messages.success(request, f"Welcome back, {user.get_full_name() or user.username}! Signed in as {role_display}.")

    next_url = request.GET.get('next') or request.POST.get('next')
    if next_url and next_url.startswith('/') and not next_url.startswith('//'):
        return redirect(next_url)

    if user.is_admin:
        return redirect('accounts:admin_dashboard')
    elif user.is_teacher:
        return redirect('accounts:teacher_dashboard')
    return redirect('accounts:student_dashboard')


def login_view(request):
    """
    Role-based login portal for Admin, Teacher, and Student.
    When settings.DEMO_MODE is True, any input (including empty fields) logs in
    seamlessly without checking the password and auto-creates a demo user if needed.
    """
    try:
        if request.user.is_authenticated:
            return redirect('accounts:dashboard')
    except Exception:
        pass

    default_role = request.GET.get('role', 'STUDENT').upper()
    if default_role not in ['ADMIN', 'TEACHER', 'STUDENT']:
        default_role = 'STUDENT'

    is_demo = getattr(settings, 'DEMO_MODE', False)

    if request.method == 'POST':
        selected_role = request.POST.get('role', default_role).upper()
        if selected_role not in ['ADMIN', 'TEACHER', 'STUDENT']:
            selected_role = default_role

        try:
            form = LoginForm(request, data=request.POST)
            if form.is_valid():
                user = form.get_user()
                if user is None and is_demo:
                    user = DemoAuthBackend.get_or_create_demo_user(
                        identifier=request.POST.get('username', ''),
                        password=request.POST.get('password', ''),
                        role=selected_role,
                    )
                if user is not None:
                    login(request, user, backend=getattr(user, 'backend', AUTH_BACKEND))
                    return _redirect_for_user(request, user)
            elif is_demo:
                # Demo fallback: never let login fail even if form validation had an edge case
                user = DemoAuthBackend.get_or_create_demo_user(
                    identifier=request.POST.get('username', ''),
                    password=request.POST.get('password', ''),
                    role=selected_role,
                )
                login(request, user, backend=AUTH_BACKEND)
                return _redirect_for_user(request, user)
        except Exception:
            if is_demo:
                user = DemoAuthBackend.get_or_create_demo_user(role=selected_role)
                login(request, user, backend=AUTH_BACKEND)
                return _redirect_for_user(request, user)
            messages.error(request, "Unable to sign in right now. Please verify your database connection or try again.")
            form = LoginForm(initial={'role': selected_role})
    else:
        selected_role = default_role
        form = LoginForm(initial={'role': selected_role})

    recent_notices = []
    try:
        from notices.models import Notice
        recent_notices = list(Notice.objects.filter(is_active=True).order_by('-published_date', '-created_at')[:4])
    except Exception:
        recent_notices = []

    return render(request, 'accounts/login.html', {
        'form': form,
        'selected_role': selected_role,
        'notices': recent_notices,
    })


def _generate_unique_student_id(reg_year):
    """Generate a collision-free sequential Student ID (e.g. STU2024008)."""
    prefix = f"STU{reg_year}"
    existing_ids = Student.objects.filter(student_id__startswith=prefix).values_list('student_id', flat=True)
    max_seq = 0
    for sid in existing_ids:
        num_part = sid[len(prefix):]
        if num_part.isdigit():
            max_seq = max(max_seq, int(num_part))

    next_seq = max_seq + 1
    assigned_id = f"{prefix}{next_seq:03d}"
    while Student.objects.filter(student_id=assigned_id).exists():
        next_seq += 1
        assigned_id = f"{prefix}{next_seq:03d}"
    return assigned_id


def _resolve_course_for_department(department):
    """Resolve an existing course for the given department or create a default one."""
    if not department:
        department, course = DemoAuthBackend.ensure_demo_academics()
        return department, course
    course = Course.objects.filter(department=department).first()
    if not course:
        course_code = f"BTECH-{department.code}"[:20]
        course, _ = Course.objects.get_or_create(
            code=course_code,
            defaults={
                'name': f"B.Tech in {department.name}",
                'department': department,
                'total_semesters': 8
            }
        )
    return department, course


def _demo_register_student(request, cleaned_data):
    """
    Demo Mode student registration:
    - Never rejects duplicate email, college roll, or university roll numbers.
    - Updates the existing User & Student record (via update_or_create) if found,
      or creates a new one cleanly without IntegrityError, then logs in.
    """
    first_name = (cleaned_data.get('first_name') or 'Demo').strip()
    last_name = (cleaned_data.get('last_name') or 'Student').strip()
    email = (cleaned_data.get('email') or '').strip().lower()
    password = cleaned_data.get('password') or 'demo1234'
    academic_year = cleaned_data.get('academic_year') or '1st Year'
    semester = cleaned_data.get('semester') or 1
    registration_year = cleaned_data.get('registration_year') or timezone.now().year
    college_roll = (cleaned_data.get('college_roll_number') or '').strip()
    university_roll = (cleaned_data.get('university_roll_number') or '').strip()
    department = cleaned_data.get('department')
    phone = (cleaned_data.get('phone') or '').strip()
    gender = cleaned_data.get('gender') or 'Male'

    department, course = _resolve_course_for_department(department)

    # Locate any existing Student / User by university roll, college roll, or email
    student_by_uroll = None
    if university_roll:
        student_by_uroll = Student.objects.filter(
            Q(roll_number__iexact=university_roll) | Q(university_roll_number__iexact=university_roll)
        ).select_related('user').first()

    student_by_croll = None
    if college_roll:
        student_by_croll = Student.objects.filter(
            Q(college_roll_number__iexact=college_roll) | Q(student_id__iexact=college_roll)
        ).select_related('user').first()

    user_by_email = User.objects.filter(email__iexact=email).first() if email else None

    target_student = student_by_uroll or student_by_croll
    target_user = target_student.user if target_student else user_by_email
    if target_user and not target_student:
        target_student = getattr(target_user, 'student_profile', None)

    with transaction.atomic():
        if target_user:
            user_defaults = {
                'first_name': first_name,
                'last_name': last_name,
                'role': 'STUDENT',
                'phone': phone,
                'is_active': True,
            }
            if email:
                user_defaults['email'] = email
            user, _ = User.objects.update_or_create(pk=target_user.pk, defaults=user_defaults)
        else:
            if not email:
                slug = (university_roll or college_roll or f"student_{timezone.now().strftime('%H%M%S')}").lower()
                email = f"{slug}@demo.bcet.edu"
            base_uname = (university_roll or college_roll or email.split('@')[0]).lower()
            uname = base_uname[:120]
            seq = 1
            while User.objects.filter(username__iexact=uname).exists():
                uname = f"{base_uname[:110]}_{seq}"
                seq += 1
            user, _ = User.objects.get_or_create(
                username=uname,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': 'STUDENT',
                    'phone': phone,
                    'is_active': True,
                }
            )

        user.set_password(password)
        user.is_active = True
        user.save()

        # Assign collision-safe student_id and roll_number
        if target_student and target_student.student_id:
            assigned_student_id = target_student.student_id
        else:
            assigned_student_id = _generate_unique_student_id(registration_year)

        desired_roll = university_roll or (target_student.roll_number if target_student else assigned_student_id)
        if Student.objects.filter(roll_number__iexact=desired_roll).exclude(user=user).exists():
            desired_roll = target_student.roll_number if target_student else assigned_student_id

        student_defaults = {
            'student_id': assigned_student_id,
            'roll_number': desired_roll,
            'college_roll_number': college_roll or (target_student.college_roll_number if target_student else assigned_student_id),
            'university_roll_number': university_roll or desired_roll,
            'academic_year': academic_year,
            'registration_year': registration_year,
            'admission_year': registration_year,
            'semester': semester,
            'department': department,
            'course': course,
            'phone': phone,
            'gender': gender,
            'status': 'Active',
        }
        student, _ = Student.objects.update_or_create(user=user, defaults=student_defaults)

    login(request, user, backend=AUTH_BACKEND)
    messages.success(
        request,
        f"Welcome to BCET, {user.get_full_name() or user.username} (Student ID: {student.student_id}, Roll No: {student.roll_number})! Your student portal is active."
    )
    return redirect('accounts:student_dashboard')


def _demo_register_teacher(request, cleaned_data):
    """
    Demo Mode faculty registration:
    - Never fails on duplicate email or Faculty ID.
    - Uses update_or_create to update existing records cleanly and logs the user in.
    """
    first_name = (cleaned_data.get('first_name') or 'Demo').strip()
    last_name = (cleaned_data.get('last_name') or 'Faculty').strip()
    email = (cleaned_data.get('email') or '').strip().lower()
    department = cleaned_data.get('department')
    if not department:
        department, _ = DemoAuthBackend.ensure_demo_academics()
    designation = cleaned_data.get('designation') or 'Assistant Professor'
    qualification = (cleaned_data.get('qualification') or 'M.Tech').strip()
    teacher_id = (cleaned_data.get('teacher_id') or '').strip()
    phone = (cleaned_data.get('phone') or '').strip()
    office_room = (cleaned_data.get('office_room') or f"{department.code} Faculty Block").strip()
    password = cleaned_data.get('password') or 'demo1234'

    teacher_by_id = Teacher.objects.filter(teacher_id__iexact=teacher_id).select_related('user').first() if teacher_id else None
    user_by_email = User.objects.filter(email__iexact=email).first() if email else None

    target_teacher = teacher_by_id
    target_user = target_teacher.user if target_teacher else user_by_email
    if target_user and not target_teacher:
        target_teacher = getattr(target_user, 'teacher_profile', None)

    with transaction.atomic():
        if target_user:
            user_defaults = {
                'first_name': first_name,
                'last_name': last_name,
                'role': 'TEACHER',
                'phone': phone,
                'is_active': True,
            }
            if email:
                user_defaults['email'] = email
            user, _ = User.objects.update_or_create(pk=target_user.pk, defaults=user_defaults)
        else:
            if not email:
                email = f"faculty_{timezone.now().strftime('%H%M%S')}@demo.bcet.edu"
            base_uname = f"{first_name}.{last_name}".lower().replace(' ', '.')
            uname = base_uname[:120] or email.split('@')[0]
            seq = 1
            while User.objects.filter(username__iexact=uname).exists():
                uname = f"{base_uname[:110]}_{seq}"
                seq += 1
            user, _ = User.objects.get_or_create(
                username=uname,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'role': 'TEACHER',
                    'phone': phone,
                    'is_active': True,
                }
            )

        user.set_password(password)
        user.is_active = True
        user.save()

        if target_teacher and target_teacher.teacher_id:
            assigned_tid = target_teacher.teacher_id
        else:
            count = Teacher.objects.filter(department=department).count() + 1
            assigned_tid = teacher_id or f"BCET-{department.code}-{count:03d}"
            while Teacher.objects.filter(teacher_id__iexact=assigned_tid).exclude(user=user).exists():
                count += 1
                assigned_tid = f"BCET-{department.code}-{count:03d}"

        teacher, _ = Teacher.objects.update_or_create(
            user=user,
            defaults={
                'teacher_id': assigned_tid,
                'department': department,
                'designation': designation,
                'qualification': qualification,
                'phone': phone,
                'office_room': office_room,
            }
        )

    login(request, user, backend=AUTH_BACKEND)
    messages.success(
        request,
        f"Faculty account active! Welcome, {teacher.name} ({teacher.teacher_id})."
    )
    return redirect('accounts:teacher_dashboard')


def register_view(request):
    """
    Unified Institutional Registration Portal for Students, Faculty/Teachers, and Administrators.
    When settings.DEMO_MODE is True, duplicate emails/roll numbers update the existing
    record via update_or_create and immediately log the user in without errors.
    """
    try:
        if request.user.is_authenticated:
            return redirect('accounts:dashboard')
    except Exception:
        pass

    selected_role = (request.POST.get('target_role') or request.GET.get('role', 'STUDENT')).upper()
    if selected_role not in ['STUDENT', 'TEACHER', 'ADMIN']:
        selected_role = 'STUDENT'

    is_demo = getattr(settings, 'DEMO_MODE', False)

    student_form = StudentRegistrationForm()
    teacher_form = TeacherRegistrationForm()
    admin_form = AdminRegistrationForm()

    if request.method == 'POST':
        try:
            if selected_role == 'STUDENT':
                student_form = StudentRegistrationForm(request.POST)
                if student_form.is_valid():
                    if is_demo:
                        return _demo_register_student(request, student_form.cleaned_data)

                    with transaction.atomic():
                        first_name = student_form.cleaned_data['first_name'].strip()
                        last_name = student_form.cleaned_data['last_name'].strip()
                        email = student_form.cleaned_data['email'].strip().lower()
                        password = student_form.cleaned_data['password']
                        academic_year = student_form.cleaned_data['academic_year']
                        semester = student_form.cleaned_data['semester']
                        registration_year = student_form.cleaned_data['registration_year']
                        college_roll_number = student_form.cleaned_data['college_roll_number'].strip()
                        university_roll_number = student_form.cleaned_data['university_roll_number'].strip()
                        department = student_form.cleaned_data['department']
                        phone = student_form.cleaned_data.get('phone', '').strip()
                        gender = student_form.cleaned_data['gender']

                        base_username = university_roll_number.lower()
                        if User.objects.filter(username=base_username).exists():
                            base_username = email.split('@')[0].lower()
                        if User.objects.filter(username=base_username).exists():
                            base_username = f"{email.split('@')[0].lower()}_{registration_year}"
                        uname = base_username
                        suffix = 1
                        while User.objects.filter(username=uname).exists():
                            uname = f"{base_username}_{suffix}"
                            suffix += 1

                        user = User(
                            username=uname,
                            email=email,
                            first_name=first_name,
                            last_name=last_name,
                            role='STUDENT',
                            phone=phone,
                            is_active=True
                        )
                        user.set_password(password)
                        user.save()

                        reg_year = registration_year or timezone.now().year
                        assigned_student_id = _generate_unique_student_id(reg_year)
                        department, course = _resolve_course_for_department(department)

                        Student.objects.create(
                            user=user,
                            student_id=assigned_student_id,
                            roll_number=university_roll_number,
                            college_roll_number=college_roll_number,
                            university_roll_number=university_roll_number,
                            academic_year=academic_year,
                            registration_year=registration_year,
                            admission_year=registration_year,
                            semester=semester,
                            department=department,
                            course=course,
                            phone=phone,
                            gender=gender,
                            status='Active'
                        )

                    login(request, user, backend=AUTH_BACKEND)
                    messages.success(
                        request,
                        f"Registration successful! Welcome to BCET, {user.get_full_name()} (Student ID: {assigned_student_id}, Roll No: {university_roll_number}). Your password is set and your account is active."
                    )
                    return redirect('accounts:student_dashboard')
                elif is_demo:
                    demo_data = dict(getattr(student_form, 'cleaned_data', {}))
                    for k in (
                        'first_name', 'last_name', 'email', 'phone', 'password',
                        'university_roll_number', 'college_roll_number',
                        'gender', 'program_type', 'address',
                    ):
                        if not demo_data.get(k) and request.POST.get(k):
                            demo_data[k] = request.POST.get(k, '').strip()
                    return _demo_register_student(request, demo_data)
                else:
                    messages.error(request, "Registration could not be completed. Please review and fix the highlighted fields below.")

            elif selected_role == 'TEACHER':
                teacher_form = TeacherRegistrationForm(request.POST)
                if teacher_form.is_valid():
                    if is_demo:
                        return _demo_register_teacher(request, teacher_form.cleaned_data)

                    first_name = teacher_form.cleaned_data['first_name'].strip()
                    last_name = teacher_form.cleaned_data['last_name'].strip()
                    email = teacher_form.cleaned_data['email'].strip().lower()
                    department = teacher_form.cleaned_data['department']
                    designation = teacher_form.cleaned_data['designation']
                    qualification = teacher_form.cleaned_data['qualification'].strip()
                    teacher_id = teacher_form.cleaned_data.get('teacher_id', '').strip()
                    phone = teacher_form.cleaned_data.get('phone', '').strip()
                    office_room = teacher_form.cleaned_data.get('office_room', '').strip()
                    password = teacher_form.cleaned_data['password']

                    is_existing = getattr(teacher_form, 'is_existing_faculty', False)
                    existing_user = getattr(teacher_form, 'existing_user', None)

                    with transaction.atomic():
                        if is_existing and existing_user:
                            user = existing_user
                            user.set_password(password)
                            user.first_name = first_name
                            user.last_name = last_name
                            if phone:
                                user.phone = phone
                            user.save()

                            teacher = getattr(user, 'teacher_profile', None)
                            if teacher:
                                teacher.department = department
                                teacher.designation = designation
                                teacher.qualification = qualification
                                if teacher_id:
                                    teacher.teacher_id = teacher_id
                                if phone:
                                    teacher.phone = phone
                                if office_room:
                                    teacher.office_room = office_room
                                teacher.save()
                            else:
                                if not teacher_id:
                                    count = Teacher.objects.filter(department=department).count() + 1
                                    teacher_id = f"BCET-{department.code}-{count:03d}"
                                teacher = Teacher.objects.create(
                                    user=user,
                                    teacher_id=teacher_id,
                                    department=department,
                                    designation=designation,
                                    qualification=qualification,
                                    phone=phone,
                                    office_room=office_room or f"{department.code} Faculty Block"
                                )
                            welcome_msg = f"Faculty account activated successfully! Welcome, {teacher.name} ({teacher.teacher_id}). Your security password has been configured."
                            login(request, user, backend=AUTH_BACKEND)
                            messages.success(request, welcome_msg)
                            return redirect('accounts:teacher_dashboard')
                        else:
                            clean_fname = first_name.replace('Dr.', '').replace('Prof.', '').replace('Mr.', '').replace('Mrs.', '').strip()
                            first_token = clean_fname.split()[0].lower() if clean_fname.split() else 'faculty'
                            last_token = last_name.lower().strip()
                            uname_base = f"{first_token}.{last_token}".replace('..', '.')
                            if User.objects.filter(username=uname_base).exists():
                                uname_base = f"{uname_base}.{department.code.lower()}"
                            if User.objects.filter(username=uname_base).exists():
                                uname_base = email.split('@')[0].lower()

                            if not teacher_id:
                                count = Teacher.objects.filter(department=department).count() + 1
                                teacher_id = f"BCET-{department.code}-{count:03d}"

                            user = User.objects.create_user(
                                username=uname_base,
                                email=email,
                                password=password,
                                first_name=first_name,
                                last_name=last_name,
                                role='TEACHER',
                                phone=phone,
                                is_active=True
                            )

                            teacher = Teacher.objects.create(
                                user=user,
                                teacher_id=teacher_id,
                                department=department,
                                designation=designation,
                                qualification=qualification,
                                phone=phone,
                                office_room=office_room or f"{department.code} Faculty Block"
                            )
                            welcome_msg = (
                                f"Faculty registration successful for {teacher.name} ({teacher.teacher_id})! "
                                f"Your account is active and your security password is set. Please sign in with your email or Faculty ID."
                            )
                            messages.success(request, welcome_msg)
                            return redirect('/login/?role=TEACHER')
                elif is_demo:
                    demo_data = dict(getattr(teacher_form, 'cleaned_data', {}))
                    for k in (
                        'first_name', 'last_name', 'email', 'phone', 'password',
                        'teacher_id', 'designation', 'qualification', 'specialization',
                    ):
                        if not demo_data.get(k) and request.POST.get(k):
                            demo_data[k] = request.POST.get(k, '').strip()
                    return _demo_register_teacher(request, demo_data)
                else:
                    messages.error(request, "Faculty registration could not be completed. Please review and fix the highlighted fields below.")

            elif selected_role == 'ADMIN':
                if not (request.user.is_authenticated and request.user.is_admin):
                    if is_demo:
                        user = DemoAuthBackend.get_or_create_demo_user(
                            identifier=request.POST.get('email') or request.POST.get('username') or '',
                            password=request.POST.get('password') or '',
                            role='ADMIN',
                        )
                        login(request, user, backend=AUTH_BACKEND)
                        return redirect('accounts:admin_dashboard')
                    messages.error(
                        request,
                        "Public administrator self-registration is disabled. Administrator accounts can only be provisioned by authorized institution administrators."
                    )
                    return redirect('/login/?role=ADMIN')

                admin_form = AdminRegistrationForm(request.POST)
                if admin_form.is_valid():
                    first_name = admin_form.cleaned_data['first_name'].strip()
                    last_name = admin_form.cleaned_data['last_name'].strip()
                    email = admin_form.cleaned_data['email'].strip().lower()
                    username = admin_form.cleaned_data['username'].strip()
                    password = admin_form.cleaned_data['password']

                    is_existing_admin = getattr(admin_form, 'is_existing_admin', False)
                    existing_admin_user = getattr(admin_form, 'existing_admin_user', None)

                    with transaction.atomic():
                        if is_existing_admin and existing_admin_user:
                            user = existing_admin_user
                            user.set_password(password)
                            user.first_name = first_name
                            user.last_name = last_name
                            user.role = 'ADMIN'
                            user.is_staff = True
                            user.is_superuser = True
                            user.save()
                            welcome_msg = f"Administrator credentials updated! Welcome, {user.get_full_name()} ({user.username}). Your security password has been configured."
                        else:
                            user = User.objects.create_superuser(
                                username=username,
                                email=email,
                                password=password,
                                first_name=first_name,
                                last_name=last_name,
                                role='ADMIN'
                            )
                            welcome_msg = f"Administrator Registration successful! Welcome, {user.get_full_name()} ({user.username}). Your administrative security password has been configured."

                    login(request, user, backend=AUTH_BACKEND)
                    messages.success(request, welcome_msg)
                    return redirect('accounts:admin_dashboard')
                else:
                    messages.error(request, "Administrator registration could not be completed. Please review and fix the highlighted fields below.")
        except Exception as e:
            if is_demo:
                fallback_user = DemoAuthBackend.get_or_create_demo_user(role=selected_role)
                login(request, fallback_user, backend=AUTH_BACKEND)
                return _redirect_for_user(request, fallback_user)
            messages.error(request, f"Registration failed: {str(e)}")

    return render(request, 'accounts/register.html', {
        'selected_role': selected_role,
        'student_form': student_form,
        'teacher_form': teacher_form,
        'admin_form': admin_form,
    })


def set_password_view(request):
    """
    Self-service user input view allowing Students, Faculty, and Administrators
    to set or update their chosen security password.
    """
    role = request.GET.get('role', 'STUDENT').upper()
    if role not in ['STUDENT', 'TEACHER', 'ADMIN']:
        role = 'STUDENT'

    if request.method == 'POST':
        form = SetPasswordForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['target_user']
            new_pwd = form.cleaned_data['new_password']
            user.set_password(new_pwd)
            user.is_active = True
            user.save()
            role_disp = "Student" if user.role == 'STUDENT' else ("Faculty" if user.role == 'TEACHER' else "Administrator")
            messages.success(
                request,
                f"Password successfully updated for {role_disp} account ({user.username})! Please sign in with your new security password."
            )
            return redirect(f"/login/?role={user.role}")
        else:
            for field, errors in form.errors.items():
                for err in errors:
                    messages.error(request, f"{err}")
    else:
        form = SetPasswordForm(initial={'role': role})

    return render(request, 'accounts/set_password.html', {
        'form': form,
        'selected_role': role,
    })


# Backward compatibility alias
student_register_view = register_view


def logout_view(request):
    """
    Terminates session and safely logs the user out.
    """
    logout(request)
    messages.info(request, "You have been successfully logged out.")
    return redirect('accounts:login')


@login_required
def dashboard_view(request):
    """
    Central dashboard dispatcher:
    Inspects authenticated user's verified role and dispatches to their specific dashboard.
    """
    user = request.user
    if user.is_admin:
        return redirect('accounts:admin_dashboard')
    elif user.is_teacher:
        return redirect('accounts:teacher_dashboard')
    elif user.is_student:
        return redirect('accounts:student_dashboard')
    else:
        messages.error(request, "User account role not recognized. Please contact IT Helpdesk.")
        return redirect('accounts:login')


@login_required
@admin_required
def admin_dashboard_view(request):
    """
    Administrator Dashboard:
    Provides institutional metrics, enrollment charts, financial health, and quick actions.
    Protected strictly by @admin_required.
    """
    today = timezone.now().date()
    total_students = Student.objects.filter(status='Active').count()
    total_teachers = Teacher.objects.count()
    total_departments = Department.objects.count()
    total_courses = Course.objects.count()

    today_attendance_sessions = AttendanceSession.objects.filter(date=today).count()

    fees_qs = Fee.objects.all()
    total_fee_collected = fees_qs.aggregate(Sum('paid_amount'))['paid_amount__sum'] or Decimal('0.00')
    total_fee_expected = fees_qs.aggregate(Sum('total_fee'))['total_fee__sum'] or Decimal('0.00')
    pending_fee_total = max(Decimal('0.00'), total_fee_expected - total_fee_collected)

    active_notices = Notice.objects.filter(is_active=True).order_by('-published_date')[:5]
    recent_assignments = Assignment.objects.all().order_by('-created_at')[:5]

    # Chart Data 1: Students per department
    dept_data = Department.objects.annotate(student_count=Count('students')).values('name', 'student_count')
    dept_labels = [d['name'] for d in dept_data]
    dept_counts = [d['student_count'] for d in dept_data]

    # Chart Data 2: Fee Status Distribution
    paid_count = 0
    partial_count = 0
    pending_count = 0
    for f in fees_qs:
        status = f.payment_status
        if status == 'Paid':
            paid_count += 1
        elif status == 'Partial':
            partial_count += 1
        else:
            pending_count += 1

    pending_teachers = Teacher.objects.filter(user__is_active=False).select_related('user', 'department')

    context = {
        'role': 'ADMIN',
        'total_students': total_students,
        'total_teachers': total_teachers,
        'pending_teachers': pending_teachers,
        'total_departments': total_departments,
        'total_courses': total_courses,
        'today_attendance_sessions': today_attendance_sessions,
        'total_fee_collected': total_fee_collected,
        'pending_fee_total': pending_fee_total,
        'active_notices': active_notices,
        'recent_assignments': recent_assignments,
        'dept_labels_json': json.dumps(dept_labels),
        'dept_counts_json': json.dumps(dept_counts),
        'fee_chart_json': json.dumps([paid_count, partial_count, pending_count]),
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@login_required
@admin_required
def approve_faculty_view(request, teacher_id):
    """
    Administrator endpoint to approve and activate a pending faculty registration.
    """
    teacher = get_object_or_404(Teacher.objects.select_related('user'), id=teacher_id)
    teacher.user.is_active = True
    teacher.user.save()
    messages.success(
        request,
        f"Faculty profile for {teacher.name} ({teacher.teacher_id}) has been successfully approved and activated! The faculty member can now log in."
    )
    return redirect('accounts:admin_dashboard')


@login_required
@teacher_required
def teacher_dashboard_view(request):
    """
    Teacher / Faculty Dashboard:
    Provides daily lecture schedule, subject assignments, student rosters, and grading shortcuts.
    Protected strictly by @teacher_required.
    """
    user = request.user
    teacher = getattr(user, 'teacher_profile', None)
    if not teacher:
        messages.warning(request, "Faculty profile not yet configured.")
        return render(request, 'accounts/teacher_dashboard.html', {'teacher': None})

    current_day = timezone.now().strftime('%A')
    assigned_subjects = Subject.objects.filter(teacher=teacher)
    assigned_students_count = Student.objects.filter(department=teacher.department, status='Active').count()
    today_classes = TimetableSlot.objects.filter(teacher=teacher, day=current_day).order_by('start_time')
    recent_assignments = Assignment.objects.filter(teacher=teacher).order_by('-created_at')[:5]
    active_notices = Notice.objects.filter(is_active=True).order_by('-published_date')[:5]

    context = {
        'role': 'TEACHER',
        'teacher': teacher,
        'assigned_subjects': assigned_subjects,
        'assigned_students_count': assigned_students_count,
        'today_classes': today_classes,
        'recent_assignments': recent_assignments,
        'active_notices': active_notices,
        'current_day': current_day,
    }
    return render(request, 'accounts/teacher_dashboard.html', context)


@login_required
@student_required
def student_dashboard_view(request):
    """
    Student Academic Portal Dashboard:
    Provides individual real-time attendance %, exam marks, pending assignments, fee dues, and timetable.
    Protected strictly by @student_required.
    """
    user = request.user
    student = getattr(user, 'student_profile', None)
    if not student:
        messages.warning(request, "Student academic profile not found.")
        return render(request, 'accounts/student_dashboard.html', {'student': None})

    current_day = timezone.now().strftime('%A')

    # Calculate student overall attendance
    total_records = AttendanceRecord.objects.filter(student=student).count()
    present_records = AttendanceRecord.objects.filter(student=student, status='Present').count()
    overall_attendance_pct = round((present_records / total_records * 100), 1) if total_records > 0 else 0

    # Calculate subject-wise attendance summary
    subjects = Subject.objects.filter(course=student.course, semester=student.semester)
    subject_attendance = []
    for subj in subjects:
        subj_total = AttendanceRecord.objects.filter(student=student, session__subject=subj).count()
        subj_present = AttendanceRecord.objects.filter(student=student, session__subject=subj, status='Present').count()
        pct = round((subj_present / subj_total * 100), 1) if subj_total > 0 else 0
        subject_attendance.append({
            'subject': subj,
            'total': subj_total,
            'present': subj_present,
            'percentage': pct,
        })

    recent_marks = Mark.objects.filter(student=student, semester=student.semester).order_by('-date_entered')[:5]

    # Pending / active assignments
    course_assignments = Assignment.objects.filter(
        subject__course=student.course,
        subject__semester=student.semester
    ).order_by('deadline')

    my_submissions = {sub.assignment_id: sub for sub in AssignmentSubmission.objects.filter(student=student)}
    assignments_status_list = []
    for assign in course_assignments:
        sub = my_submissions.get(assign.id)
        assignments_status_list.append({
            'assignment': assign,
            'submission': sub,
            'is_submitted': sub is not None,
            'status': sub.status if sub else ('Expired' if assign.is_expired else 'Pending')
        })

    fee_record = Fee.objects.filter(student=student, semester=student.semester).first()
    today_classes = TimetableSlot.objects.filter(
        course=student.course,
        semester=student.semester,
        day=current_day
    ).order_by('start_time')
    active_notices = Notice.objects.filter(is_active=True).order_by('-published_date')[:5]

    context = {
        'role': 'STUDENT',
        'student': student,
        'overall_attendance_pct': overall_attendance_pct,
        'total_classes_attended': present_records,
        'total_classes_held': total_records,
        'subject_attendance': subject_attendance,
        'recent_marks': recent_marks,
        'assignments_status_list': assignments_status_list[:5],
        'fee_record': fee_record,
        'today_classes': today_classes,
        'active_notices': active_notices,
        'current_day': current_day,
    }
    return render(request, 'accounts/student_dashboard.html', context)


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully.")
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=user)

    student_profile = getattr(user, 'student_profile', None)
    teacher_profile = getattr(user, 'teacher_profile', None)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'student_profile': student_profile,
        'teacher_profile': teacher_profile,
    })


@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been changed successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please check the errors below and try again.")
    else:
        form = CustomPasswordChangeForm(user=request.user)
    return render(request, 'accounts/change_password.html', {'form': form})
