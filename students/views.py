from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.contrib.auth import get_user_model
from django.utils import timezone

from accounts.decorators import admin_required, admin_or_teacher_required
from .models import Student
from .forms import StudentAddForm, StudentEditForm
from academics.models import Department, Course
from attendance.models import AttendanceRecord
from marks.models import Mark
from fees.models import Fee

User = get_user_model()

@login_required
@admin_or_teacher_required
def student_list(request):
    search_query = request.GET.get('search', '').strip()
    dept_id = request.GET.get('department')
    semester = request.GET.get('semester')
    status = request.GET.get('status')

    students = Student.objects.select_related('user', 'department', 'course').order_by('-id')

    if search_query:
        students = students.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(roll_number__icontains=search_query) |
            Q(college_roll_number__icontains=search_query) |
            Q(university_roll_number__icontains=search_query) |
            Q(student_id__icontains=search_query)
        )
    if dept_id:
        students = students.filter(department_id=dept_id)
    if semester:
        students = students.filter(semester=semester)
    if status:
        students = students.filter(status=status)

    paginator = Paginator(students, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    departments = Department.objects.all()

    return render(request, 'students/student_list.html', {
        'page_obj': page_obj,
        'departments': departments,
        'search_query': search_query,
        'selected_dept': dept_id,
        'selected_sem': semester,
        'selected_status': status,
        'total_count': students.count(),
    })


@login_required
@admin_required
def student_add(request):
    if request.method == 'POST':
        form = StudentAddForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # 1. Create User
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                        role='STUDENT',
                        phone=form.cleaned_data['phone']
                    )
                    # 2. Create Student profile
                    student = form.save(commit=False)
                    student.user = user

                    # Default academic_year and registration_year if omitted from form
                    if not student.registration_year:
                        student.registration_year = student.admission_year or timezone.now().year
                    if not student.academic_year:
                        sem = student.semester or 1
                        year_num = min(4, max(1, (sem + 1) // 2))
                        suffix = {1: '1st', 2: '2nd', 3: '3rd', 4: '4th'}[year_num]
                        student.academic_year = f"{suffix} Year"
                    if not student.university_roll_number and student.roll_number:
                        student.university_roll_number = student.roll_number

                    # Auto-generate unique Student ID if left blank
                    if not student.student_id:
                        reg_year = student.registration_year or timezone.now().year
                        prefix = f"STU{reg_year}"
                        existing_ids = Student.objects.filter(student_id__startswith=prefix).values_list('student_id', flat=True)
                        max_seq = 0
                        for sid in existing_ids:
                            num_part = sid[len(prefix):]
                            if num_part.isdigit():
                                max_seq = max(max_seq, int(num_part))
                        next_seq = max_seq + 1
                        assigned_student_id = f"{prefix}{next_seq:03d}"
                        while Student.objects.filter(student_id=assigned_student_id).exists():
                            next_seq += 1
                            assigned_student_id = f"{prefix}{next_seq:03d}"
                        student.student_id = assigned_student_id

                    student.save()

                    messages.success(request, f"Student '{student.name}' (Roll: {student.roll_number}) enrolled successfully!")
                    return redirect('students:student_list')
            except Exception as e:
                messages.error(request, f"Error creating student record: {str(e)}")
    else:
        form = StudentAddForm()

    return render(request, 'students/student_form.html', {'form': form, 'title': 'Register New Student'})


@login_required
@admin_or_teacher_required
def student_detail(request, pk):
    student = get_object_or_404(Student.objects.select_related('user', 'department', 'course'), pk=pk)
    
    # Calculate attendance
    total_records = AttendanceRecord.objects.filter(student=student).count()
    present_records = AttendanceRecord.objects.filter(student=student, status='Present').count()
    attendance_pct = round((present_records / total_records * 100), 1) if total_records > 0 else 0

    # Recent marks
    marks = Mark.objects.filter(student=student).select_related('subject').order_by('-date_entered')

    # Fees
    fee_records = Fee.objects.filter(student=student).order_by('-semester')

    return render(request, 'students/student_detail.html', {
        'student': student,
        'total_records': total_records,
        'present_records': present_records,
        'attendance_pct': attendance_pct,
        'marks': marks,
        'fee_records': fee_records,
    })


@login_required
@admin_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentEditForm(request.POST, instance=student)
        if form.is_valid():
            with transaction.atomic():
                user = student.user
                user.first_name = form.cleaned_data['first_name']
                user.last_name = form.cleaned_data['last_name']
                user.email = form.cleaned_data['email']
                user.phone = form.cleaned_data['phone']
                user.save()
                updated_student = form.save(commit=False)
                if not updated_student.registration_year:
                    updated_student.registration_year = student.registration_year or updated_student.admission_year or timezone.now().year
                if not updated_student.academic_year:
                    sem = updated_student.semester or 1
                    year_num = min(4, max(1, (sem + 1) // 2))
                    suffix = {1: '1st', 2: '2nd', 3: '3rd', 4: '4th'}[year_num]
                    updated_student.academic_year = f"{suffix} Year"
                if updated_student.university_roll_number:
                    updated_student.roll_number = updated_student.university_roll_number
                updated_student.save()
                messages.success(request, f"Student record for '{updated_student.name}' updated successfully.")
                return redirect('students:student_detail', pk=updated_student.pk)
    else:
        form = StudentEditForm(instance=student)

    return render(request, 'students/student_form.html', {'form': form, 'title': 'Edit Student Profile', 'student': student})


@login_required
@admin_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        user = student.user
        name = student.name
        student.delete()
        if user:
            user.delete()
        messages.success(request, f"Student '{name}' and login account have been removed.")
        return redirect('students:student_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': f"{student.name} (Roll: {student.roll_number})",
        'object_type': 'Student',
        'cancel_url': 'students:student_list',
    })
