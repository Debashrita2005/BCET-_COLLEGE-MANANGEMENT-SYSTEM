from django.contrib import admin
from .models import Mark


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'exam_type', 'semester', 'marks_obtained', 'maximum_marks', 'grade', 'result_status')
    list_filter = ('exam_type', 'semester', 'subject__department')
    search_fields = ('student__roll_number', 'student__user__first_name', 'student__user__last_name', 'subject__code', 'subject__name')
