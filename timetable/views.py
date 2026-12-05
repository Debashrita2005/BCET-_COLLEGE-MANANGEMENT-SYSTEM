from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from accounts.decorators import admin_required
from .models import TimetableSlot
from .forms import TimetableSlotForm
from academics.models import Department, Course, Subject
from students.models import Student
from teachers.models import Teacher

@login_required
def view_timetable(request):
    user = request.user
    selected_dept = request.GET.get('department')
    selected_course = request.GET.get('course')
    selected_sem = request.GET.get('semester')
    view_mode = request.GET.get('mode', 'course') # 'course' or 'faculty'

    courses = Course.objects.all()
    departments = Department.objects.all()

    # Automatic pre-filling for Student
    if user.is_student and hasattr(user, 'student_profile'):
        stu = user.student_profile
        if not selected_course:
            selected_course = stu.course_id
        if not selected_sem:
            selected_sem = stu.semester
        if not selected_dept:
            selected_dept = stu.department_id

    # Filter timetable slots
    slots = TimetableSlot.objects.select_related('department', 'course', 'subject', 'teacher')

    if user.is_teacher and view_mode == 'faculty':
        teacher = getattr(user, 'teacher_profile', None)
        slots = slots.filter(teacher=teacher)
    else:
        if selected_course:
            try:
                slots = slots.filter(course_id=int(selected_course))
            except (ValueError, TypeError):
                selected_course = None
        if selected_sem:
            try:
                slots = slots.filter(semester=int(selected_sem))
            except (ValueError, TypeError):
                selected_sem = None
        if selected_dept:
            try:
                slots = slots.filter(department_id=int(selected_dept))
            except (ValueError, TypeError):
                selected_dept = None

    # Group slots by day
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    timetable_by_day = {day: [] for day in days_order}

    for slot in slots.order_by('start_time'):
        if slot.day in timetable_by_day:
            timetable_by_day[slot.day].append(slot)

    return render(request, 'timetable/view_timetable.html', {
        'timetable_by_day': timetable_by_day,
        'departments': departments,
        'courses': courses,
        'selected_dept': selected_dept,
        'selected_course': selected_course,
        'selected_sem': selected_sem,
        'view_mode': view_mode,
        'days_order': days_order,
    })


@login_required
@admin_required
def slot_add(request):
    if request.method == 'POST':
        form = TimetableSlotForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Timetable lecture slot scheduled successfully.")
            return redirect('timetable:view_timetable')
    else:
        form = TimetableSlotForm()
    return render(request, 'timetable/slot_form.html', {'form': form, 'title': 'Schedule Timetable Slot'})


@login_required
@admin_required
def slot_edit(request, pk):
    slot = get_object_or_404(TimetableSlot, pk=pk)
    if request.method == 'POST':
        form = TimetableSlotForm(request.POST, instance=slot)
        if form.is_valid():
            form.save()
            messages.success(request, "Timetable slot updated successfully.")
            return redirect('timetable:view_timetable')
    else:
        form = TimetableSlotForm(instance=slot)
    return render(request, 'timetable/slot_form.html', {'form': form, 'title': 'Edit Timetable Slot', 'slot': slot})


@login_required
@admin_required
def slot_delete(request, pk):
    slot = get_object_or_404(TimetableSlot, pk=pk)
    if request.method == 'POST':
        slot.delete()
        messages.success(request, "Timetable slot removed.")
        return redirect('timetable:view_timetable')
    return render(request, 'academics/confirm_delete.html', {
        'object': f"{slot.day} ({slot.start_time.strftime('%H:%M')} - {slot.end_time.strftime('%H:%M')}) - {slot.subject.name}",
        'object_type': 'Timetable Slot',
        'cancel_url': 'timetable:view_timetable',
    })
