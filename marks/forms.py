from django import forms
from django.core.exceptions import ValidationError
from .models import Mark
from academics.models import Subject
from students.models import Student

class MarkForm(forms.ModelForm):
    class Meta:
        model = Mark
        fields = ['student', 'subject', 'exam_type', 'semester', 'marks_obtained', 'maximum_marks']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'exam_type': forms.Select(attrs={'class': 'form-select'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'marks_obtained': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'placeholder': 'e.g. 78.5'}),
            'maximum_marks': forms.NumberInput(attrs={'class': 'form-control', 'step': '1', 'value': '100'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        obtained = cleaned_data.get('marks_obtained')
        maximum = cleaned_data.get('maximum_marks')

        if obtained is not None and maximum is not None:
            if obtained > maximum:
                raise ValidationError("Marks obtained cannot exceed maximum marks.")
            if obtained < 0:
                raise ValidationError("Marks obtained cannot be negative.")
        return cleaned_data
