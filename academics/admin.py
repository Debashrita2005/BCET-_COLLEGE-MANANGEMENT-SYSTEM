from django.contrib import admin
from .models import Department, Course, Subject


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'established_year')
    search_fields = ('code', 'name')
    ordering = ('name',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'total_semesters')
    list_filter = ('department',)
    search_fields = ('code', 'name')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'course', 'semester', 'subject_type', 'credits', 'teacher')
    list_filter = ('department', 'course', 'semester', 'subject_type')
    search_fields = ('code', 'name', 'teacher__teacher_id', 'teacher__user__first_name', 'teacher__user__last_name')
