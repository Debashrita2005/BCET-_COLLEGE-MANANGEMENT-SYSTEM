from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

class Mark(models.Model):
    EXAM_TYPE_CHOICES = [
        ('Internal', 'Internal Assessment'),
        ('Mid Semester', 'Mid Semester Examination'),
        ('End Semester', 'End Semester Examination'),
        ('Assignment', 'Assignment Test'),
        ('Practical', 'Practical Lab Exam'),
    ]

    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='marks')
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='marks')
    exam_type = models.CharField(max_length=40, choices=EXAM_TYPE_CHOICES, default='Mid Semester')
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    maximum_marks = models.DecimalField(max_digits=5, decimal_places=2, default=100.00, validators=[MinValueValidator(Decimal('1.00'))])
    semester = models.PositiveIntegerField(default=5)
    entered_by = models.ForeignKey('teachers.Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='entered_marks')
    date_entered = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-semester', 'subject', 'exam_type']
        unique_together = ('student', 'subject', 'exam_type', 'semester')

    def __str__(self):
        return f"{self.student.roll_number} - {self.subject.code} ({self.exam_type}): {self.marks_obtained}/{self.maximum_marks}"

    @property
    def percentage(self):
        if self.maximum_marks > 0:
            return round((self.marks_obtained / self.maximum_marks) * 100, 2)
        return Decimal('0.00')

    @property
    def grade(self):
        pct = self.percentage
        if pct >= 90:
            return 'A+'
        elif pct >= 80:
            return 'A'
        elif pct >= 70:
            return 'B+'
        elif pct >= 60:
            return 'B'
        elif pct >= 50:
            return 'C'
        elif pct >= 40:
            return 'P'
        else:
            return 'F'

    @property
    def result_status(self):
        return 'Pass' if self.percentage >= 40 else 'Fail'
