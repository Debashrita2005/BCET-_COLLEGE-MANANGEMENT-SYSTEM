from django.contrib import admin
from .models import AttendanceSession, AttendanceRecord


class AttendanceRecordInline(admin.TabularInline):
    model = AttendanceRecord
    extra = 0
    raw_id_fields = ('student',)


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ('subject', 'date', 'semester', 'teacher', 'present_count', 'absent_count')
    list_filter = ('semester', 'date', 'subject__department')
    search_fields = ('subject__code', 'subject__name', 'teacher__teacher_id')
    inlines = [AttendanceRecordInline]


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'session', 'status')
    list_filter = ('status', 'session__semester', 'session__date')
    search_fields = ('student__roll_number', 'student__student_id', 'session__subject__code')
