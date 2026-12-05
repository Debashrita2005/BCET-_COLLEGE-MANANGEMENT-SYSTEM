from django import forms
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Fee
from students.models import Student

class FeeForm(forms.ModelForm):
    class Meta:
        model = Fee
        fields = ['student', 'academic_year', 'semester', 'total_fee', 'paid_amount', 'due_date', 'remarks']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'academic_year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2024-2025'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'total_fee': forms.NumberInput(attrs={'class': 'form-control', 'step': '100', 'placeholder': 'e.g. 45000'}),
            'paid_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '100', 'placeholder': 'e.g. 25000'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'remarks': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Tuition fee + Lab development charges'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        total = cleaned_data.get('total_fee')
        paid = cleaned_data.get('paid_amount')

        if total is not None and paid is not None:
            if paid > total:
                raise ValidationError("Paid amount cannot exceed total fee amount.")
            if paid < 0:
                raise ValidationError("Paid amount cannot be negative.")
        return cleaned_data


class QuickPaymentForm(forms.Form):
    payment_amount = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal('1.00'),
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Amount to pay (₹)'})
    )
    remarks = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Transaction ID / Bank Ref No.'})
    )
