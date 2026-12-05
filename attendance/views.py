from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
from django.db.models import Count, Q

from accounts.decorators import admin_required, teacher_required, student_required, admin_or_teacher_required
from .models import AttendanceSession, AttendanceRecord
from academics.models import Subject, Course, Department
from students.models import Student
from teachers.models import Teacher

@login_required
@admin_or_teacher_required
def take_attendance(request):
    user = request.user
    today = timezone.now().date()
    
    # Subjects available to select
    if user.is_admin:
        subjects = Subject.objects.all().select_related('course')
    else:
        teacher = getattr(user, 'teacher_profile', None)
        subjects = Subject.objects.filter(teacher=teacher).select_related('course')

    subject_id = request.GET.get('subject')
    date_str = request.GET.get('date', str(today))
    semester = request.GET.get('semester')

    selected_subject = None
    students = []
    student_entries = []
    existing_records_map = {}

    if subject_id:
        selected_subject = get_object_or_404(Subject, pk=subject_id)
        if not user.is_admin and selected_subject.teacher != getattr(user, 'teacher_profile', None):
            messages.error(request, "Access denied. You can only mark attendance for your assigned subjects.")
            return redirect('attendance:take_attendance')
        if not semester:
            semester = selected_subject.semester

        # Fetch eligible active students enrolled in this course & semester
        students = Student.objects.filter(
            course=selected_subject.course,
            semester=semester,
            status='Active'
        ).select_related('user').order_by('roll_number')

        # Check if attendance already marked for this subject, date, and semester
        existing_session = AttendanceSession.objects.filter(
            subject=selected_subject,
            date=date_str,
            semester=semester
        ).first()

        existing_records_map = {}
        if existing_session:
            for rec in existing_session.records.all():
                existing_records_map[rec.student_id] = rec.status

        student_entries = []
        for stu in students:
            cur_status = existing_records_map.get(stu.id, 'Present') if existing_records_map else 'Present'
            student_entries.append({
                'student': stu,
                'status': cur_status
            })

    if request.method == 'POST':
        post_subject_id = request.POST.get('subject_id')
        post_date = request.POST.get('date')
        post_semester = request.POST.get('semester')
        remarks = request.POST.get('remarks', '')

        target_subject = get_object_or_404(Subject, pk=post_subject_id)
        teacher_inst = getattr(user, 'teacher_profile', None)
        if not user.is_admin and target_subject.teacher != teacher_inst:
            messages.error(request, "Access denied. You can only record attendance for your assigned subjects.")
            return redirect('attendance:take_attendance')
        teacher_inst = teacher_inst or target_subject.teacher

        try:
            with transaction.atomic():
                session, created = AttendanceSession.objects.get_or_create(
                    subject=target_subject,
                    date=post_date,
                    semester=post_semester,
                    defaults={'teacher': teacher_inst, 'remarks': remarks}
                )
                if not created:
                    session.teacher = teacher_inst
                    session.remarks = remarks
                    session.save()

                # Get students for this session
                active_students = Student.objects.filter(
                    course=target_subject.course,
                    semester=post_semester,
                    status='Active'
                )

                for stu in active_students:
                    status_val = request.POST.get(f'status_{stu.id}', 'Absent')
                    AttendanceRecord.objects.update_or_create(
                        session=session,
                        student=stu,
                        defaults={'status': status_val}
                    )

                action_verb = "recorded" if created else "updated"
                messages.success(request, f"Attendance successfully {action_verb} for {target_subject.code} on {post_date}!")
                return redirect('attendance:session_detail', pk=session.pk)

        except Exception as e:
            messages.error(request, f"Failed to save attendance: {str(e)}")

    return render(request, 'attendance/take_attendance.html', {
        'subjects': subjects,
        'selected_subject': selected_subject,
        'selected_date': date_str,
        'selected_semester': semester,
        'students': students,
        'student_entries': student_entries,
        'existing_records_map': existing_records_map,
    })


@login_required
@admin_or_teacher_required
def attendance_history(request):
    user = request.user
    sessions = AttendanceSession.objects.select_related('subject', 'teacher', 'subject__course').all()

    if user.is_teacher and not user.is_admin:
        sessions = sessions.filter(teacher__user=user)

    subject_id = request.GET.get('subject')
    date_filter = request.GET.get('date')

    if subject_id:
        sessions = sessions.filter(subject_id=subject_id)
    if date_filter:
        sessions = sessions.filter(date=date_filter)

    subjects = Subject.objects.all()

    return render(request, 'attendance/attendance_history.html', {
        'sessions': sessions[:50],
        'subjects': subjects,
        'selected_subject': subject_id,
        'selected_date': date_filter,
    })


@login_required
@admin_or_teacher_required
def session_detail(request, pk):
    session = get_object_or_404(AttendanceSession.objects.select_related('subject', 'teacher', 'subject__course'), pk=pk)
    if not request.user.is_admin:
        teacher = getattr(request.user, 'teacher_profile', None)
        if session.teacher != teacher and session.subject.teacher != teacher:
            messages.error(request, "Access denied. You can only view attendance sessions for your own subjects.")
            return redirect('attendance:attendance_history')
    records = session.records.select_related('student', 'student__user').all()

    present_count = records.filter(status='Present').count()
    absent_count = records.filter(status='Absent').count()
    total_count = records.count()
    pct = round((present_count / total_count * 100), 1) if total_count > 0 else 0

    return render(request, 'attendance/session_detail.html', {
        'session': session,
        'records': records,
        'present_count': present_count,
        'absent_count': absent_count,
        'total_count': total_count,
        'pct': pct,
    })


@login_required
@student_required
def student_attendance(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.warning(request, "No student academic profile is linked to this account.")
        return redirect('accounts:dashboard')
    
    # Calculate overall attendance
    total_records = AttendanceRecord.objects.filter(student=student).count()
    present_records = AttendanceRecord.objects.filter(student=student, status='Present').count()
    overall_pct = round((present_records / total_records * 100), 1) if total_records > 0 else 0

    # Subject-wise attendance calculation
    subjects = Subject.objects.filter(course=student.course, semester=student.semester)
    subject_stats = []

    for s in subjects:
        s_total = AttendanceRecord.objects.filter(student=student, session__subject=s).count()
        s_present = AttendanceRecord.objects.filter(student=student, session__subject=s, status='Present').count()
        s_pct = round((s_present / s_total * 100), 1) if s_total > 0 else 0
        subject_stats.append({
            'subject': s,
            'total': s_total,
            'present': s_present,
            'absent': s_total - s_present,
            'percentage': s_pct,
            'is_eligible': s_pct >= 75
        })

    # Detailed session logs
    recent_records = AttendanceRecord.objects.filter(student=student).select_related('session', 'session__subject').order_by('-session__date')[:30]

    return render(request, 'attendance/student_attendance.html', {
        'student': student,
        'overall_pct': overall_pct,
        'total_records': total_records,
        'present_records': present_records,
        'subject_stats': subject_stats,
        'recent_records': recent_records,
    })
