from django.db import models
from django.utils import timezone

class AttendanceSession(models.Model):
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='attendance_sessions')
    teacher = models.ForeignKey('teachers.Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='marked_attendance')
    date = models.DateField(default=timezone.now)
    semester = models.PositiveIntegerField(default=5)
    remarks = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']
        unique_together = ('subject', 'date', 'semester')

    def __str__(self):
        return f"{self.subject.name} - {self.date} (Sem {self.semester})"

    @property
    def total_students(self):
        return self.records.count()

    @property
    def present_count(self):
        return self.records.filter(status='Present').count()

    @property
    def absent_count(self):
        return self.records.filter(status='Absent').count()


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('Present', 'Present'),
        ('Absent', 'Absent'),
    ]

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Present')

    class Meta:
        unique_together = ('session', 'student')
        ordering = ['student__roll_number']

    def __str__(self):
        return f"{self.student.roll_number} - {self.session.subject.code} ({self.status})"
