from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Notice

class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ['title', 'category', 'description', 'published_date', 'expiry_date', 'attachment', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Schedule for Mid-Term Examination Autumn 2026'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Detailed announcement body...'}),
            'published_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pub_date = cleaned_data.get('published_date')
        exp_date = cleaned_data.get('expiry_date')

        if pub_date and exp_date and exp_date < pub_date:
            raise ValidationError("Expiry date cannot be earlier than the published date.")
        return cleaned_data
