from django.db import models
from django.conf import settings

class Student(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
        ('Graduated', 'Graduated'),
    ]

    YEAR_CHOICES = [
        ('1st Year', '1st Year'),
        ('2nd Year', '2nd Year'),
        ('3rd Year', '3rd Year'),
        ('4th Year', '4th Year'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=25, unique=True, help_text="Unique Student ID (e.g. STU2024001)")
    roll_number = models.CharField(max_length=30, unique=True, help_text="Official University Roll No.")
    college_roll_number = models.CharField(max_length=35, blank=True, null=True, help_text="College Roll Number")
    university_roll_number = models.CharField(max_length=35, blank=True, null=True, help_text="University Roll Number")
    academic_year = models.CharField(max_length=20, choices=YEAR_CHOICES, default='1st Year', blank=True, help_text="Current Academic Year")
    registration_year = models.PositiveIntegerField(default=2024, help_text="Registration Year")
    department = models.ForeignKey('academics.Department', on_delete=models.SET_NULL, null=True, related_name='students')
    course = models.ForeignKey('academics.Course', on_delete=models.SET_NULL, null=True, related_name='students')
    semester = models.PositiveIntegerField(default=5)
    admission_year = models.PositiveIntegerField(default=2022)
    dob = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    guardian_name = models.CharField(max_length=120, blank=True)
    guardian_phone = models.CharField(max_length=15, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Active')

    class Meta:
        ordering = ['roll_number']

    @property
    def name(self):
        full_name = self.user.get_full_name()
        return full_name if full_name else self.user.username

    @property
    def email(self):
        return self.user.email

    def __str__(self):
        return f"{self.name} (Roll: {self.roll_number})"
