from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'roll_number', 'college_roll_number', 'name', 'department', 'course', 'semester', 'status')
    list_filter = ('department', 'course', 'semester', 'academic_year', 'status', 'gender')
    search_fields = (
        'student_id', 'roll_number', 'college_roll_number', 'university_roll_number',
        'user__username', 'user__email', 'user__first_name', 'user__last_name',
    )
    raw_id_fields = ('user',)
