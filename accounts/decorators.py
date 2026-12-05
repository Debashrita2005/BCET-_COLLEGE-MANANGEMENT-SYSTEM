from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import reverse

def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if request.user.is_admin:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Administrator privileges required.")
        return redirect('accounts:dashboard')
    return _wrapped_view

def teacher_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if request.user.is_teacher or request.user.is_admin:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Faculty privileges required.")
        return redirect('accounts:dashboard')
    return _wrapped_view

def student_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if request.user.is_student or request.user.is_admin:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Student portal only.")
        return redirect('accounts:dashboard')
    return _wrapped_view

def admin_or_teacher_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if request.user.is_admin or request.user.is_teacher:
            return view_func(request, *args, **kwargs)
        messages.error(request, "Access denied. Authorized academic staff only.")
        return redirect('accounts:dashboard')
    return _wrapped_view
