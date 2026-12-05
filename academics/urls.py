import os
import sys
from pathlib import Path
from django.urls import path

# Support direct script execution without "relative import" package errors
if __name__ == "__main__" and __package__ is None:
    BASE_DIR = Path(__file__).resolve().parent.parent
    if str(BASE_DIR) not in sys.path:
        sys.path.insert(0, str(BASE_DIR))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "college_management.settings")
    import django
    django.setup()
    from academics import views
else:
    from . import views

app_name = 'academics'

urlpatterns = [
    # Departments
    path('departments/', views.department_list, name='department_list'),
    path('departments/add/', views.department_add, name='department_add'),
    path('departments/<int:pk>/edit/', views.department_edit, name='department_edit'),
    path('departments/<int:pk>/delete/', views.department_delete, name='department_delete'),

    # Courses
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.course_add, name='course_add'),
    path('courses/<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('courses/<int:pk>/delete/', views.course_delete, name='course_delete'),

    # Subjects
    path('subjects/', views.subject_list, name='subject_list'),
    path('subjects/add/', views.subject_add, name='subject_add'),
    path('subjects/<int:pk>/edit/', views.subject_edit, name='subject_edit'),
    path('subjects/<int:pk>/delete/', views.subject_delete, name='subject_delete'),
]

if __name__ == "__main__":
    from django.core.management import execute_from_command_line
    print("=" * 65)
    print("College Management System: Academics App")
    print("[SUCCESS] All Academics URL patterns and views loaded cleanly.")
    print("Development server URL: http://127.0.0.1:8000/")
    print("=" * 65)
    manage_py = BASE_DIR / "manage.py"
    execute_from_command_line([str(manage_py), "check"])
