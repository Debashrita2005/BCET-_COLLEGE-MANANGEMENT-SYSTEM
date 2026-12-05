from django.db import models
from django.conf import settings
from django.utils import timezone

class Teacher(models.Model):
    DESIGNATION_CHOICES = [
        ('Professor', 'Professor'),
        ('Associate Professor', 'Associate Professor'),
        ('Assistant Professor', 'Assistant Professor'),
        ('Associate Professor & HOD', 'Associate Professor & HOD'),
        ('Assistant Professor & HOD', 'Assistant Professor & HOD'),
        ('Principal & Professor', 'Principal & Professor'),
        ('Workshop Superintendent', 'Workshop Superintendent'),
        ('Lecturer', 'Lecturer'),
        ('HOD', 'Head of Department'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='teacher_profile')
    teacher_id = models.CharField(max_length=25, unique=True, help_text="e.g. TCH202401")
    department = models.ForeignKey('academics.Department', on_delete=models.SET_NULL, null=True, related_name='teachers')
    designation = models.CharField(max_length=50, choices=DESIGNATION_CHOICES, default='Assistant Professor')
    qualification = models.CharField(max_length=120, blank=True, help_text="e.g. M.Tech, Ph.D in CSE")
    joining_date = models.DateField(default=timezone.now)
    phone = models.CharField(max_length=15, blank=True)
    office_room = models.CharField(max_length=40, blank=True, default='Faculty Block A')

    class Meta:
        ordering = ['teacher_id']

    @property
    def name(self):
        full_name = self.user.get_full_name()
        return full_name if full_name else self.user.username

    @property
    def email(self):
        return self.user.email

    def __str__(self):
        return f"{self.name} ({self.teacher_id}) - {self.designation}"
