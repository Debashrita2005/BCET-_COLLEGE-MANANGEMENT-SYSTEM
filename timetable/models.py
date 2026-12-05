from django.db import models

class TimetableSlot(models.Model):
    DAY_CHOICES = [
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    ]

    department = models.ForeignKey('academics.Department', on_delete=models.CASCADE, related_name='timetable_slots')
    course = models.ForeignKey('academics.Course', on_delete=models.CASCADE, related_name='timetable_slots')
    semester = models.PositiveIntegerField(default=5)
    day = models.CharField(max_length=15, choices=DAY_CHOICES, default='Monday')
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='timetable_slots')
    teacher = models.ForeignKey('teachers.Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='timetable_slots')
    room_number = models.CharField(max_length=40, default='Room 301, Academic Block')

    class Meta:
        ordering = ['day', 'start_time']

    def __str__(self):
        return f"{self.day} {self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')}: {self.subject.code} ({self.room_number})"
