def user_role_context(request):
    """
    Provides role flags and profile shortcuts to all templates globally.
    """
    context = {
        'is_admin': False,
        'is_teacher': False,
        'is_student': False,
        'user_profile': None,
        'user_role_display': 'Guest',
    }
    if request.user.is_authenticated:
        role = getattr(request.user, 'role', 'STUDENT')
        context['is_admin'] = (role == 'ADMIN') or request.user.is_superuser
        context['is_teacher'] = (role == 'TEACHER')
        context['is_student'] = (role == 'STUDENT')
        context['user_role_display'] = request.user.get_role_display() if hasattr(request.user, 'get_role_display') else role

        if context['is_teacher'] and hasattr(request.user, 'teacher_profile'):
            context['user_profile'] = request.user.teacher_profile
        elif context['is_student'] and hasattr(request.user, 'student_profile'):
            context['user_profile'] = request.user.student_profile
    return context
