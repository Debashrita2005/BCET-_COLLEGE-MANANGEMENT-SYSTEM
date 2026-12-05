from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from decimal import Decimal

from accounts.decorators import admin_required, student_required
from .models import Fee
from .forms import FeeForm, QuickPaymentForm
from students.models import Student

@login_required
@admin_required
def fee_list(request):
    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status')
    semester = request.GET.get('semester')

    fees = Fee.objects.select_related('student', 'student__user', 'student__department').all()

    if search_query:
        fees = fees.filter(
            Q(student__user__first_name__icontains=search_query) |
            Q(student__user__last_name__icontains=search_query) |
            Q(student__roll_number__icontains=search_query)
        )
    if semester:
        fees = fees.filter(semester=semester)

    # Compute financial aggregates
    all_fees = Fee.objects.all()
    total_expected = all_fees.aggregate(Sum('total_fee'))['total_fee__sum'] or Decimal('0.00')
    total_collected = all_fees.aggregate(Sum('paid_amount'))['paid_amount__sum'] or Decimal('0.00')
    total_dues = max(Decimal('0.00'), total_expected - total_collected)

    # In-memory status filtering because payment_status is a calculated property
    filtered_fees = []
    for f in fees:
        if not status_filter or f.payment_status == status_filter:
            filtered_fees.append(f)

    return render(request, 'fees/fee_list.html', {
        'fees': filtered_fees,
        'total_expected': total_expected,
        'total_collected': total_collected,
        'total_dues': total_dues,
        'search_query': search_query,
        'selected_status': status_filter,
        'selected_semester': semester,
    })


@login_required
@admin_required
def fee_add(request):
    if request.method == 'POST':
        form = FeeForm(request.POST)
        if form.is_valid():
            fee = form.save()
            messages.success(request, f"Fee invoice created for {fee.student.name} (Sem {fee.semester}).")
            return redirect('fees:fee_list')
    else:
        form = FeeForm()
    return render(request, 'fees/fee_form.html', {'form': form, 'title': 'Create Student Fee Invoice'})


@login_required
@admin_required
def fee_edit(request, pk):
    fee = get_object_or_404(Fee, pk=pk)
    if request.method == 'POST':
        form = FeeForm(request.POST, instance=fee)
        if form.is_valid():
            form.save()
            messages.success(request, f"Fee record for {fee.student.name} updated.")
            return redirect('fees:fee_list')
    else:
        form = FeeForm(instance=fee)
    return render(request, 'fees/fee_form.html', {'form': form, 'title': 'Edit Fee Record', 'fee': fee})


@login_required
@admin_required
def record_payment(request, pk):
    fee = get_object_or_404(Fee, pk=pk)
    if request.method == 'POST':
        form = QuickPaymentForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['payment_amount']
            ref_notes = form.cleaned_data['remarks']

            if amount > fee.due_amount:
                messages.error(request, f"Payment amount cannot exceed remaining due of ₹{fee.due_amount}.")
            else:
                fee.paid_amount += amount
                if ref_notes:
                    fee.remarks = f"{fee.remarks} | Rec: ₹{amount} ({ref_notes})".strip(' | ')
                fee.save()
                messages.success(request, f"Payment of ₹{amount} recorded successfully! Status: {fee.payment_status}")
                return redirect('fees:fee_receipt', pk=fee.pk)
    else:
        form = QuickPaymentForm()

    return render(request, 'fees/record_payment.html', {'fee': fee, 'form': form})


@login_required
@admin_required
def fee_delete(request, pk):
    fee = get_object_or_404(Fee, pk=pk)
    if request.method == 'POST':
        student_name = fee.student.name
        fee.delete()
        messages.success(request, f"Fee record for {student_name} deleted.")
        return redirect('fees:fee_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': f"{fee.student.name} - Sem {fee.semester} (₹{fee.total_fee})",
        'object_type': 'Fee Record',
        'cancel_url': 'fees:fee_list',
    })


@login_required
def fee_receipt(request, pk):
    fee = get_object_or_404(Fee.objects.select_related('student', 'student__user', 'student__department', 'student__course'), pk=pk)

    # Only Administrators or the owning Student can view fee receipts
    if not request.user.is_admin and (not request.user.is_student or fee.student.user != request.user):
        messages.error(request, "Access unauthorized.")
        return redirect('accounts:dashboard')

    return render(request, 'fees/fee_receipt.html', {'fee': fee})


@login_required
@student_required
def student_fees(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.warning(request, "No student academic profile is linked to this account.")
        return redirect('accounts:dashboard')
    fee_records = Fee.objects.filter(student=student).order_by('-semester')

    total_fees = sum(f.total_fee for f in fee_records)
    total_paid = sum(f.paid_amount for f in fee_records)
    total_due = max(Decimal('0.00'), total_fees - total_paid)

    return render(request, 'fees/student_fees.html', {
        'student': student,
        'fee_records': fee_records,
        'total_fees': total_fees,
        'total_paid': total_paid,
        'total_due': total_due,
    })
