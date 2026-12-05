from django.contrib import admin
from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_id', 'name', 'department', 'designation', 'phone', 'joining_date')
    list_filter = ('department', 'designation')
    search_fields = ('teacher_id', 'user__username', 'user__email', 'user__first_name', 'user__last_name', 'qualification')
    raw_id_fields = ('user',)
