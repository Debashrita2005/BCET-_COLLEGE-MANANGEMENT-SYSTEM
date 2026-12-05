from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.contrib.auth import get_user_model

from accounts.decorators import admin_required, teacher_required
from .models import Teacher
from .forms import TeacherAddForm, TeacherEditForm
from academics.models import Department, Subject
from students.models import Student
from timetable.models import TimetableSlot

User = get_user_model()

@login_required
@admin_required
def teacher_list(request):
    search_query = request.GET.get('search', '').strip()
    dept_id = request.GET.get('department')
    designation = request.GET.get('designation')

    teachers = Teacher.objects.select_related('user', 'department').prefetch_related('assigned_subjects').all()

    if search_query:
        teachers = teachers.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(teacher_id__icontains=search_query) |
            Q(designation__icontains=search_query)
        )
    if dept_id:
        teachers = teachers.filter(department_id=dept_id)
    if designation:
        teachers = teachers.filter(designation=designation)

    departments = Department.objects.all()
    designations = Teacher.DESIGNATION_CHOICES

    return render(request, 'teachers/teacher_list.html', {
        'teachers': teachers,
        'departments': departments,
        'designations': designations,
        'search_query': search_query,
        'selected_dept': dept_id,
        'selected_designation': designation,
    })


@login_required
@admin_required
def teacher_add(request):
    if request.method == 'POST':
        form = TeacherAddForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                        role='TEACHER',
                        phone=form.cleaned_data['phone']
                    )
                    teacher = form.save(commit=False)
                    teacher.user = user
                    teacher.save()

                    messages.success(request, f"Faculty member '{teacher.name}' ({teacher.teacher_id}) registered successfully!")
                    return redirect('teachers:teacher_list')
            except Exception as e:
                messages.error(request, f"Error registering teacher: {str(e)}")
    else:
        form = TeacherAddForm()

    return render(request, 'teachers/teacher_form.html', {'form': form, 'title': 'Register New Faculty Member'})


@login_required
@admin_required
def teacher_detail(request, pk):
    teacher = get_object_or_404(Teacher.objects.select_related('user', 'department'), pk=pk)
    assigned_subjects = teacher.assigned_subjects.all().select_related('course')
    schedule = TimetableSlot.objects.filter(teacher=teacher).order_by('day', 'start_time')

    return render(request, 'teachers/teacher_detail.html', {
        'teacher': teacher,
        'assigned_subjects': assigned_subjects,
        'schedule': schedule,
    })


@login_required
@admin_required
def teacher_edit(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherEditForm(request.POST, instance=teacher)
        if form.is_valid():
            with transaction.atomic():
                user = teacher.user
                user.first_name = form.cleaned_data['first_name']
                user.last_name = form.cleaned_data['last_name']
                user.email = form.cleaned_data['email']
                user.phone = form.cleaned_data['phone']
                user.save()
                form.save()
                messages.success(request, f"Faculty profile for '{teacher.name}' updated successfully.")
                return redirect('teachers:teacher_detail', pk=teacher.pk)
    else:
        form = TeacherEditForm(instance=teacher)

    return render(request, 'teachers/teacher_form.html', {'form': form, 'title': 'Edit Faculty Profile', 'teacher': teacher})


@login_required
@admin_required
def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        user = teacher.user
        name = teacher.name
        teacher.delete()
        if user:
            user.delete()
        messages.success(request, f"Faculty member '{name}' has been deleted.")
        return redirect('teachers:teacher_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': f"{teacher.name} ({teacher.teacher_id})",
        'object_type': 'Faculty Member',
        'cancel_url': 'teachers:teacher_list',
    })


# ---------------- TEACHER SELF VIEWS ---------------- #
@login_required
@teacher_required
def my_subjects(request):
    teacher = getattr(request.user, 'teacher_profile', None)
    if not teacher:
        messages.warning(request, "No faculty profile is linked to this account.")
        return redirect('accounts:dashboard')
    subjects = Subject.objects.filter(teacher=teacher).select_related('course', 'department')

    # Subject enrollment statistics
    subjects_data = []
    for s in subjects:
        student_count = Student.objects.filter(course=s.course, semester=s.semester, status='Active').count()
        subjects_data.append({
            'subject': s,
            'student_count': student_count,
        })

    return render(request, 'teachers/my_subjects.html', {
        'teacher': teacher,
        'subjects_data': subjects_data,
    })
