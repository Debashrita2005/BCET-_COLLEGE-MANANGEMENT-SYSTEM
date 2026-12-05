from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Assignment, AssignmentSubmission
from academics.models import Subject

class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'subject', 'deadline', 'attachment']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Mini Project Milestone 1 - Database Schema'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Provide problem statement and submission guidelines'}),
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'deadline': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def clean_deadline(self):
        deadline = self.cleaned_data.get('deadline')
        if deadline and deadline < timezone.now():
            raise ValidationError("Assignment deadline cannot be set in the past.")
        return deadline


class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['submission_file', 'submission_text']
        widgets = {
            'submission_file': forms.FileInput(attrs={'class': 'form-control'}),
            'submission_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter your submission notes, comments, or repository/documentation link'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        file_obj = cleaned_data.get('submission_file')
        text_obj = cleaned_data.get('submission_text')

        if not file_obj and not text_obj:
            raise ValidationError("Please provide either a submission file or submission notes/link.")
        return cleaned_data


class SubmissionGradeForm(forms.ModelForm):
    class Meta:
        model = AssignmentSubmission
        fields = ['marks_awarded', 'remarks']
        widgets = {
            'marks_awarded': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'placeholder': 'Score (e.g. 25)'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Evaluation feedback'}),
        }
