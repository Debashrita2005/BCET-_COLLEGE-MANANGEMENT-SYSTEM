from django.db import models
from django.conf import settings
from django.utils import timezone

class Notice(models.Model):
    CATEGORY_CHOICES = [
        ('Academic', 'Academic Notice'),
        ('Examination', 'Examination Schedule & Results'),
        ('Event', 'Campus Events & Workshops'),
        ('Holiday', 'Holidays & Closures'),
        ('General', 'General Announcement'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='General')
    published_date = models.DateField(default=timezone.now)
    expiry_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    attachment = models.FileField(upload_to='notices/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-published_date', '-created_at']

    def __str__(self):
        return f"[{self.category}] {self.title}"

    @property
    def is_current(self):
        if not self.is_active:
            return False
        if self.expiry_date and self.expiry_date < timezone.now().date():
            return False
        return True
