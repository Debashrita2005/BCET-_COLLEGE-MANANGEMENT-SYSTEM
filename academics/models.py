from django.db import models

class Department(models.Model):
    code = models.CharField(max_length=15, unique=True, help_text="e.g. CSE, IT, ECE")
    name = models.CharField(max_length=120, unique=True, help_text="e.g. Computer Science & Engineering")
    description = models.TextField(blank=True)
    established_year = models.PositiveIntegerField(default=2000)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True, help_text="e.g. BTECH-CSE")
    name = models.CharField(max_length=120, help_text="e.g. B.Tech Computer Science & Engineering")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='courses')
    total_semesters = models.PositiveIntegerField(default=8)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Subject(models.Model):
    TYPE_CHOICES = [
        ('Theory', 'Theory'),
        ('Practical', 'Practical / Lab'),
        ('Sessional', 'Sessional / Project'),
        ('Mandatory', 'Mandatory / Audit'),
    ]

    code = models.CharField(max_length=30, help_text="e.g. CS501")
    name = models.CharField(max_length=140, help_text="e.g. Database Management Systems")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='subjects')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subjects')
    semester = models.PositiveIntegerField(default=5)
    credits = models.DecimalField(max_digits=3, decimal_places=1, default=3.0)
    subject_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Theory')
    teacher = models.ForeignKey('teachers.Teacher', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_subjects')

    class Meta:
        ordering = ['semester', 'code']
        unique_together = ('course', 'code')

    def __str__(self):
        return f"{self.code} - {self.name} (Sem {self.semester})"
