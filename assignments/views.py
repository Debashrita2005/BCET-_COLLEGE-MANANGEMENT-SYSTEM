from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from accounts.decorators import admin_required, teacher_required, student_required, admin_or_teacher_required
from .models import Assignment, AssignmentSubmission
from .forms import AssignmentForm, AssignmentSubmissionForm, SubmissionGradeForm
from academics.models import Subject
from students.models import Student
from teachers.models import Teacher

@login_required
def assignment_list(request):
    user = request.user
    subject_id = request.GET.get('subject')

    if user.is_student:
        return redirect('assignments:student_assignments')

    assignments = Assignment.objects.select_related('subject', 'teacher', 'subject__course').all()

    if user.is_teacher and not user.is_admin:
        teacher = getattr(user, 'teacher_profile', None)
        assignments = assignments.filter(teacher=teacher)
        subjects = Subject.objects.filter(teacher=teacher)
    else:
        subjects = Subject.objects.all()

    if subject_id:
        assignments = assignments.filter(subject_id=subject_id)

    return render(request, 'assignments/assignment_list.html', {
        'assignments': assignments,
        'subjects': subjects,
        'selected_subject': subject_id,
    })


@login_required
@admin_or_teacher_required
def assignment_create(request):
    user = request.user
    initial = {}
    if request.GET.get('subject'):
        initial['subject'] = request.GET.get('subject')

    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            if user.is_teacher:
                assignment.teacher = user.teacher_profile
            elif user.is_admin:
                # If admin is creating, use the subject's assigned teacher or first teacher
                assignment.teacher = assignment.subject.teacher or Teacher.objects.first()
            assignment.save()
            messages.success(request, f"Assignment '{assignment.title}' created successfully!")
            return redirect('assignments:assignment_list')
    else:
        form = AssignmentForm(initial=initial)
        if user.is_teacher and not user.is_admin:
            form.fields['subject'].queryset = Subject.objects.filter(teacher=user.teacher_profile)

    return render(request, 'assignments/assignment_form.html', {'form': form, 'title': 'Create New Assignment'})


@login_required
@admin_or_teacher_required
def assignment_detail(request, pk):
    assignment = get_object_or_404(Assignment.objects.select_related('subject', 'teacher'), pk=pk)
    if not request.user.is_admin and assignment.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only view submissions for your own assignments.")
        return redirect('assignments:assignment_list')
    submissions = assignment.submissions.select_related('student', 'student__user').all()

    return render(request, 'assignments/assignment_detail.html', {
        'assignment': assignment,
        'submissions': submissions,
    })


@login_required
@admin_or_teacher_required
def assignment_edit(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if not request.user.is_admin and assignment.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only edit your own assignments.")
        return redirect('assignments:assignment_list')
    if request.method == 'POST':
        form = AssignmentForm(request.POST, request.FILES, instance=assignment)
        if request.user.is_teacher and not request.user.is_admin:
            form.fields['subject'].queryset = Subject.objects.filter(teacher=request.user.teacher_profile)
        if form.is_valid():
            form.save()
            messages.success(request, f"Assignment '{assignment.title}' updated successfully.")
            return redirect('assignments:assignment_detail', pk=assignment.pk)
    else:
        form = AssignmentForm(instance=assignment)
        if request.user.is_teacher and not request.user.is_admin:
            form.fields['subject'].queryset = Subject.objects.filter(teacher=request.user.teacher_profile)
    return render(request, 'assignments/assignment_form.html', {'form': form, 'title': 'Edit Assignment', 'assignment': assignment})


@login_required
@admin_or_teacher_required
def assignment_delete(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if not request.user.is_admin and assignment.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only delete your own assignments.")
        return redirect('assignments:assignment_list')
    if request.method == 'POST':
        title = assignment.title
        assignment.delete()
        messages.success(request, f"Assignment '{title}' deleted.")
        return redirect('assignments:assignment_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': assignment.title,
        'object_type': 'Course Assignment',
        'cancel_url': 'assignments:assignment_list',
    })


# ---------------- STUDENT PORTAL ASSIGNMENTS ---------------- #
@login_required
@student_required
def student_assignments(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.warning(request, "No student academic profile is linked to this account.")
        return redirect('accounts:dashboard')
    
    # Assignments for student's course and semester
    assignments = Assignment.objects.filter(
        subject__course=student.course,
        subject__semester=student.semester
    ).select_related('subject', 'teacher').order_by('deadline')

    # Student's submissions mapping
    submissions_map = {
        sub.assignment_id: sub for sub in AssignmentSubmission.objects.filter(student=student)
    }

    assignment_items = []
    for a in assignments:
        sub = submissions_map.get(a.id)
        status_label = 'Pending'
        if sub:
            status_label = sub.status
        elif a.is_expired:
            status_label = 'Overdue'

        assignment_items.append({
            'assignment': a,
            'submission': sub,
            'status': status_label,
            'is_submitted': sub is not None,
        })

    return render(request, 'assignments/student_assignments.html', {
        'student': student,
        'assignment_items': assignment_items,
    })


@login_required
@student_required
def submit_assignment(request, pk):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.warning(request, "No student academic profile is linked to this account.")
        return redirect('accounts:dashboard')
    assignment = get_object_or_404(Assignment, pk=pk)
    if assignment.subject.course_id != student.course_id or assignment.subject.semester != student.semester:
        messages.error(request, "Access denied. This assignment does not belong to your enrolled course or semester.")
        return redirect('assignments:student_assignments')

    existing_sub = AssignmentSubmission.objects.filter(assignment=assignment, student=student).first()

    if request.method == 'POST':
        form = AssignmentSubmissionForm(request.POST, request.FILES, instance=existing_sub)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.assignment = assignment
            sub.student = student
            sub.save()
            messages.success(request, f"Your submission for '{assignment.title}' was successfully uploaded!")
            return redirect('assignments:student_assignments')
    else:
        form = AssignmentSubmissionForm(instance=existing_sub)

    return render(request, 'assignments/submit_assignment.html', {
        'assignment': assignment,
        'form': form,
        'existing_sub': existing_sub,
    })


@login_required
@admin_or_teacher_required
def grade_submission(request, pk):
    submission = get_object_or_404(AssignmentSubmission.objects.select_related('assignment', 'student'), pk=pk)
    if not request.user.is_admin and submission.assignment.teacher != getattr(request.user, 'teacher_profile', None):
        messages.error(request, "Access denied. You can only grade submissions for your own assignments.")
        return redirect('assignments:assignment_list')
    if request.method == 'POST':
        form = SubmissionGradeForm(request.POST, instance=submission)
        if form.is_valid():
            form.save()
            messages.success(request, f"Evaluation score recorded for {submission.student.name}.")
            return redirect('assignments:assignment_detail', pk=submission.assignment.pk)
    else:
        form = SubmissionGradeForm(instance=submission)

    return render(request, 'assignments/grade_submission.html', {
        'submission': submission,
        'form': form,
    })
