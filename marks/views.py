from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, Avg, Q
from decimal import Decimal, InvalidOperation

from accounts.decorators import admin_required, teacher_required, student_required, admin_or_teacher_required
from .models import Mark
from .forms import MarkForm
from academics.models import Subject, Course
from students.models import Student
from teachers.models import Teacher

@login_required
@admin_or_teacher_required
def enter_marks(request):
    user = request.user
    if user.is_admin:
        subjects = Subject.objects.all().select_related('course')
    else:
        teacher = getattr(user, 'teacher_profile', None)
        subjects = Subject.objects.filter(teacher=teacher).select_related('course')

    subject_id = request.GET.get('subject')
    exam_type = request.GET.get('exam_type', 'Mid Semester')
    max_marks = request.GET.get('max_marks', '100')
    semester = request.GET.get('semester')

    selected_subject = None
    students_data = []

    if subject_id:
        selected_subject = get_object_or_404(Subject, pk=subject_id)
        if not user.is_admin and selected_subject.teacher != getattr(user, 'teacher_profile', None):
            messages.error(request, "Access denied. You can only enter marks for your assigned subjects.")
            return redirect('marks:enter_marks')
        if not semester:
            semester = selected_subject.semester

        students = Student.objects.filter(
            course=selected_subject.course,
            semester=semester,
            status='Active'
        ).select_related('user').order_by('roll_number')

        # Existing marks map
        existing_marks = {
            m.student_id: m for m in Mark.objects.filter(
                subject=selected_subject,
                exam_type=exam_type,
                semester=semester
            )
        }

        for stu in students:
            existing_m = existing_marks.get(stu.id)
            students_data.append({
                'student': stu,
                'existing_mark': existing_m.marks_obtained if existing_m else '',
                'grade': existing_m.grade if existing_m else '',
            })

    if request.method == 'POST':
        post_subject_id = request.POST.get('subject_id')
        post_exam_type = request.POST.get('exam_type')
        post_semester = request.POST.get('semester')
        try:
            post_max_marks = Decimal(request.POST.get('max_marks', '100'))
            if post_max_marks <= 0:
                raise ValueError("Maximum marks must be positive.")
        except (InvalidOperation, ValueError):
            messages.error(request, "Invalid maximum marks value.")
            return redirect('marks:enter_marks')

        target_subject = get_object_or_404(Subject, pk=post_subject_id)
        teacher_inst = getattr(user, 'teacher_profile', None)
        if not user.is_admin and target_subject.teacher != teacher_inst:
            messages.error(request, "Access denied. You can only enter marks for your assigned subjects.")
            return redirect('marks:enter_marks')

        active_students = Student.objects.filter(
            course=target_subject.course,
            semester=post_semester,
            status='Active'
        )

        success_count = 0
        try:
            with transaction.atomic():
                for stu in active_students:
                    mark_val = request.POST.get(f'marks_{stu.id}', '').strip()
                    if mark_val != '':
                        dec_marks = Decimal(mark_val)
                        if dec_marks < 0 or dec_marks > post_max_marks:
                            messages.error(request, f"Invalid marks for {stu.roll_number}: must be between 0 and {post_max_marks}")
                            continue

                        Mark.objects.update_or_create(
                            student=stu,
                            subject=target_subject,
                            exam_type=post_exam_type,
                            semester=post_semester,
                            defaults={
                                'marks_obtained': dec_marks,
                                'maximum_marks': post_max_marks,
                                'entered_by': teacher_inst,
                            }
                        )
                        success_count += 1

                messages.success(request, f"Successfully recorded marks for {success_count} student(s) in {target_subject.code} ({post_exam_type})!")
                return redirect('marks:marks_list')
        except Exception as e:
            messages.error(request, f"Error saving marks: {str(e)}")

    return render(request, 'marks/enter_marks.html', {
        'subjects': subjects,
        'selected_subject': selected_subject,
        'selected_exam_type': exam_type,
        'selected_max_marks': max_marks,
        'selected_semester': semester,
        'students_data': students_data,
        'exam_types': Mark.EXAM_TYPE_CHOICES,
    })


@login_required
@admin_or_teacher_required
def marks_list(request):
    user = request.user
    marks = Mark.objects.select_related('student', 'student__user', 'subject', 'subject__course').all()
    if user.is_teacher and not user.is_admin:
        teacher = getattr(user, 'teacher_profile', None)
        marks = marks.filter(Q(subject__teacher=teacher) | Q(entered_by=teacher))
        subjects = Subject.objects.filter(teacher=teacher)
    else:
        subjects = Subject.objects.all()

    subject_id = request.GET.get('subject')
    exam_type = request.GET.get('exam_type')
    semester = request.GET.get('semester')
    search = request.GET.get('search', '').strip()

    if subject_id:
        marks = marks.filter(subject_id=subject_id)
    if exam_type:
        marks = marks.filter(exam_type=exam_type)
    if semester:
        marks = marks.filter(semester=semester)
    if search:
        marks = marks.filter(
            Q(student__user__first_name__icontains=search) |
            Q(student__user__last_name__icontains=search) |
            Q(student__roll_number__icontains=search)
        )

    return render(request, 'marks/marks_list.html', {
        'marks': marks[:100],
        'subjects': subjects,
        'exam_types': Mark.EXAM_TYPE_CHOICES,
        'selected_subject': subject_id,
        'selected_exam_type': exam_type,
        'selected_semester': semester,
        'search_query': search,
    })


@login_required
@admin_or_teacher_required
def mark_edit(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    if not request.user.is_admin and mark.subject.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only edit marks for your assigned subjects.")
        return redirect('marks:marks_list')
    if request.method == 'POST':
        form = MarkForm(request.POST, instance=mark)
        if form.is_valid():
            form.save()
            messages.success(request, f"Marks updated for {mark.student.roll_number} in {mark.subject.code}.")
            return redirect('marks:marks_list')
    else:
        form = MarkForm(instance=mark)
    return render(request, 'marks/mark_form.html', {'form': form, 'title': 'Edit Student Mark', 'mark': mark})


@login_required
@admin_or_teacher_required
def mark_delete(request, pk):
    mark = get_object_or_404(Mark, pk=pk)
    if not request.user.is_admin and mark.subject.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only delete marks for your assigned subjects.")
        return redirect('marks:marks_list')
    if request.method == 'POST':
        mark.delete()
        messages.success(request, "Mark entry deleted.")
        return redirect('marks:marks_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': f"{mark.student.roll_number} - {mark.subject.code} ({mark.exam_type})",
        'object_type': 'Academic Mark Record',
        'cancel_url': 'marks:marks_list',
    })


@login_required
@student_required
def student_results(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.warning(request, "No student academic profile is linked to this account.")
        return redirect('accounts:dashboard')
    raw_sem = request.GET.get('semester', str(student.semester))
    try:
        selected_semester = str(int(raw_sem))
    except (ValueError, TypeError):
        selected_semester = str(student.semester)

    marks_qs = Mark.objects.filter(student=student, semester=selected_semester).select_related('subject')
    
    # Calculate semester total and overall percentage
    total_obtained = sum(m.marks_obtained for m in marks_qs)
    total_max = sum(m.maximum_marks for m in marks_qs)
    semester_pct = round((total_obtained / total_max * 100), 2) if total_max > 0 else 0

    passed_count = sum(1 for m in marks_qs if m.result_status == 'Pass')
    failed_count = sum(1 for m in marks_qs if m.result_status == 'Fail')

    return render(request, 'marks/student_results.html', {
        'student': student,
        'marks': marks_qs,
        'selected_semester': selected_semester,
        'total_obtained': total_obtained,
        'total_max': total_max,
        'semester_pct': semester_pct,
        'passed_count': passed_count,
        'failed_count': failed_count,
        'available_semesters': range(1, student.semester + 1),
    })
