from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class Fee(models.Model):
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='fee_records')
    academic_year = models.CharField(max_length=20, default='2024-2025')
    semester = models.PositiveIntegerField(default=5)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.00'))])
    due_date = models.DateField()
    remarks = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-academic_year', '-semester', 'student']
        unique_together = ('student', 'academic_year', 'semester')

    def __str__(self):
        return f"{self.student.roll_number} - Sem {self.semester} ({self.academic_year})"

    @property
    def due_amount(self):
        due = self.total_fee - self.paid_amount
        return max(Decimal('0.00'), due)

    @property
    def payment_status(self):
        if self.paid_amount >= self.total_fee and self.total_fee > 0:
            return 'Paid'
        elif self.paid_amount > 0:
            return 'Partial'
        return 'Pending'

    @property
    def status_badge_class(self):
        status = self.payment_status
        if status == 'Paid':
            return 'success'
        elif status == 'Partial':
            return 'warning'
        return 'danger'
