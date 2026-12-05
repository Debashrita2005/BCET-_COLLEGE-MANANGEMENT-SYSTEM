from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q

from accounts.decorators import admin_required
from .models import Department, Course, Subject
from .forms import DepartmentForm, CourseForm, SubjectForm

# ----------------- DEPARTMENT MANAGEMENT ----------------- #
@login_required
@admin_required
def department_list(request):
    search_query = request.GET.get('search', '').strip()
    departments = Department.objects.annotate(
        course_count=Count('courses', distinct=True),
        teacher_count=Count('teachers', distinct=True),
        student_count=Count('students', distinct=True)
    )

    if search_query:
        departments = departments.filter(
            Q(name__icontains=search_query) | Q(code__icontains=search_query)
        )

    return render(request, 'academics/department_list.html', {
        'departments': departments,
        'search_query': search_query,
    })


@login_required
@admin_required
def department_add(request):
    if request.method == 'POST':
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Department created successfully.")
            return redirect('academics:department_list')
    else:
        form = DepartmentForm()
    return render(request, 'academics/department_form.html', {'form': form, 'title': 'Add Department'})


@login_required
@admin_required
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            form.save()
            messages.success(request, f"Department '{department.name}' updated successfully.")
            return redirect('academics:department_list')
    else:
        form = DepartmentForm(instance=department)
    return render(request, 'academics/department_form.html', {'form': form, 'title': 'Edit Department', 'department': department})


@login_required
@admin_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == 'POST':
        dept_name = department.name
        department.delete()
        messages.success(request, f"Department '{dept_name}' has been deleted.")
        return redirect('academics:department_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': department,
        'object_type': 'Department',
        'cancel_url': 'academics:department_list',
    })


# ----------------- COURSE & SUBJECT MANAGEMENT ----------------- #
@login_required
@admin_required
def course_list(request):
    dept_id = request.GET.get('department')
    search_query = request.GET.get('search', '').strip()

    courses = Course.objects.all().select_related('department').prefetch_related('subjects', 'subjects__teacher')
    departments = Department.objects.all()

    if dept_id:
        courses = courses.filter(department_id=dept_id)
    if search_query:
        courses = courses.filter(Q(name__icontains=search_query) | Q(code__icontains=search_query))

    return render(request, 'academics/course_list.html', {
        'courses': courses,
        'departments': departments,
        'selected_dept': dept_id,
        'search_query': search_query,
    })


@login_required
@admin_required
def course_add(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Program / Course added successfully.")
            return redirect('academics:course_list')
    else:
        form = CourseForm()
    return render(request, 'academics/course_form.html', {'form': form, 'title': 'Add Academic Program'})


@login_required
@admin_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            messages.success(request, f"Course '{course.name}' updated successfully.")
            return redirect('academics:course_list')
    else:
        form = CourseForm(instance=course)
    return render(request, 'academics/course_form.html', {'form': form, 'title': 'Edit Academic Program', 'course': course})


@login_required
@admin_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        c_name = course.name
        course.delete()
        messages.success(request, f"Course '{c_name}' deleted successfully.")
        return redirect('academics:course_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': course,
        'object_type': 'Course / Program',
        'cancel_url': 'academics:course_list',
    })


@login_required
@admin_required
def subject_add(request):
    initial = {}
    if request.GET.get('course'):
        initial['course'] = request.GET.get('course')
    if request.GET.get('department'):
        initial['department'] = request.GET.get('department')

    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject created and assigned successfully.")
            return redirect('academics:course_list')
    else:
        form = SubjectForm(initial=initial)
    return render(request, 'academics/subject_form.html', {'form': form, 'title': 'Add Course Subject'})


@login_required
@admin_required
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, f"Subject '{subject.name}' updated successfully.")
            return redirect('academics:course_list')
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'academics/subject_form.html', {'form': form, 'title': 'Edit Subject', 'subject': subject})


@login_required
@admin_required
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        s_name = subject.name
        subject.delete()
        messages.success(request, f"Subject '{s_name}' deleted successfully.")
        return redirect('academics:course_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': subject,
        'object_type': 'Subject',
        'cancel_url': 'academics:course_list',
    })


@login_required
def subject_list(request):
    dept_id = request.GET.get('department')
    course_id = request.GET.get('course')
    semester = request.GET.get('semester')
    search = request.GET.get('search')

    subjects = Subject.objects.select_related('department', 'course', 'teacher').all()
    if dept_id:
        subjects = subjects.filter(department_id=dept_id)
    if course_id:
        subjects = subjects.filter(course_id=course_id)
    if semester:
        subjects = subjects.filter(semester=semester)
    if search:
        subjects = subjects.filter(
            Q(name__icontains=search) | Q(code__icontains=search)
        )

    departments = Department.objects.all()
    courses = Course.objects.all()

    return render(request, 'academics/subject_list.html', {
        'subjects': subjects,
        'departments': departments,
        'courses': courses,
        'selected_dept': dept_id,
        'selected_course': course_id,
        'selected_semester': semester,
        'search': search,
    })

