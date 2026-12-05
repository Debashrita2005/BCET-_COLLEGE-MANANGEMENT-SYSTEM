from django.contrib import admin
from .models import Fee


@admin.register(Fee)
class FeeAdmin(admin.ModelAdmin):
    list_display = ('student', 'academic_year', 'semester', 'total_fee', 'paid_amount', 'due_amount', 'payment_status', 'due_date')
    list_filter = ('academic_year', 'semester', 'due_date')
    search_fields = ('student__roll_number', 'student__student_id', 'student__user__first_name', 'student__user__last_name')
