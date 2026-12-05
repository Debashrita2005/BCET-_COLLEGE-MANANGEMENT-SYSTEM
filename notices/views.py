from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone

from accounts.decorators import admin_required, admin_or_teacher_required
from .models import Notice
from .forms import NoticeForm

@login_required
def notice_list(request):
    search_query = request.GET.get('search', '').strip()
    category = request.GET.get('category')

    notices = Notice.objects.all()

    # Students only see active and unexpired notices
    if request.user.is_student:
        today = timezone.now().date()
        notices = notices.filter(is_active=True).filter(Q(expiry_date__isnull=True) | Q(expiry_date__gte=today))

    if search_query:
        notices = notices.filter(Q(title__icontains=search_query) | Q(description__icontains=search_query))
    if category:
        notices = notices.filter(category=category)

    return render(request, 'notices/notice_list.html', {
        'notices': notices,
        'search_query': search_query,
        'selected_category': category,
        'categories': Notice.CATEGORY_CHOICES,
    })


@login_required
def notice_detail(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if request.user.is_student and not notice.is_current:
        messages.error(request, "This notice is no longer active.")
        return redirect('notices:notice_list')
    return render(request, 'notices/notice_detail.html', {'notice': notice})


@login_required
@admin_or_teacher_required
def notice_create(request):
    if request.method == 'POST':
        form = NoticeForm(request.POST, request.FILES)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.created_by = request.user
            notice.save()
            messages.success(request, f"Notice '{notice.title}' published successfully.")
            return redirect('notices:notice_list')
    else:
        form = NoticeForm(initial={'published_date': timezone.now().date()})
    return render(request, 'notices/notice_form.html', {'form': form, 'title': 'Publish Campus Notice'})


@login_required
@admin_or_teacher_required
def notice_edit(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if not request.user.is_admin and notice.created_by != request.user:
        messages.error(request, "You can only edit notices published by yourself.")
        return redirect('notices:notice_list')

    if request.method == 'POST':
        form = NoticeForm(request.POST, request.FILES, instance=notice)
        if form.is_valid():
            form.save()
            messages.success(request, f"Notice '{notice.title}' updated successfully.")
            return redirect('notices:notice_detail', pk=notice.pk)
    else:
        form = NoticeForm(instance=notice)
    return render(request, 'notices/notice_form.html', {'form': form, 'title': 'Edit Campus Notice', 'notice': notice})


@login_required
@admin_or_teacher_required
def notice_delete(request, pk):
    notice = get_object_or_404(Notice, pk=pk)
    if not request.user.is_admin and notice.created_by != request.user:
        messages.error(request, "You can only delete notices published by yourself.")
        return redirect('notices:notice_list')

    if request.method == 'POST':
        title = notice.title
        notice.delete()
        messages.success(request, f"Notice '{title}' deleted.")
        return redirect('notices:notice_list')
    return render(request, 'academics/confirm_delete.html', {
        'object': notice.title,
        'object_type': 'Campus Notice',
        'cancel_url': 'notices:notice_list',
    })
