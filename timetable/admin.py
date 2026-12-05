from django.contrib import admin
from .models import TimetableSlot


@admin.register(TimetableSlot)
class TimetableSlotAdmin(admin.ModelAdmin):
    list_display = ('day', 'start_time', 'end_time', 'course', 'semester', 'subject', 'teacher', 'room_number')
    list_filter = ('day', 'department', 'course', 'semester')
    search_fields = ('subject__code', 'subject__name', 'room_number', 'teacher__teacher_id')
