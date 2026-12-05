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
    try:
        user = getattr(request, 'user', None)
        if user is not None and user.is_authenticated:
            role = getattr(user, 'role', 'STUDENT')
            context['is_admin'] = (role == 'ADMIN') or user.is_superuser
            context['is_teacher'] = (role == 'TEACHER')
            context['is_student'] = (role == 'STUDENT')
            context['user_role_display'] = user.get_role_display() if hasattr(user, 'get_role_display') else role

            if context['is_teacher'] and hasattr(user, 'teacher_profile'):
                context['user_profile'] = user.teacher_profile
            elif context['is_student'] and hasattr(user, 'student_profile'):
                context['user_profile'] = user.student_profile
    except Exception:
        pass
    return context
