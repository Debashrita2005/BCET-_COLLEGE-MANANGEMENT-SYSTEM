from django.contrib import admin
from .models import Assignment, AssignmentSubmission


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'teacher', 'deadline', 'submission_count', 'created_at')
    list_filter = ('subject__department', 'subject__semester', 'deadline')
    search_fields = ('title', 'subject__code', 'subject__name', 'teacher__teacher_id')


@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'student', 'status', 'marks_awarded', 'submitted_at')
    list_filter = ('status', 'submitted_at')
    search_fields = ('assignment__title', 'student__roll_number', 'student__user__first_name')
