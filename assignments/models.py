from django.db import models
from django.utils import timezone

class Assignment(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='assignments')
    teacher = models.ForeignKey('teachers.Teacher', on_delete=models.CASCADE, related_name='assignments_created')
    deadline = models.DateTimeField()
    attachment = models.FileField(upload_to='assignments/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-deadline', '-created_at']

    def __str__(self):
        return f"{self.title} - {self.subject.code}"

    @property
    def is_expired(self):
        return timezone.now() > self.deadline

    @property
    def submission_count(self):
        return self.submissions.count()


class AssignmentSubmission(models.Model):
    STATUS_CHOICES = [
        ('Submitted', 'Submitted On Time'),
        ('Late', 'Submitted Late'),
    ]

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='assignment_submissions')
    submission_file = models.FileField(upload_to='submissions/', blank=True, null=True)
    submission_text = models.TextField(blank=True, help_text="Submission notes or repository link")
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Submitted')
    remarks = models.TextField(blank=True)
    marks_awarded = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ('assignment', 'student')
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.student.roll_number} - {self.assignment.title}"

    def save(self, *args, **kwargs):
        # Automatically mark Late if submitted after deadline
        if self.assignment and self.assignment.deadline:
            if timezone.now() > self.assignment.deadline:
                self.status = 'Late'
        super().save(*args, **kwargs)
