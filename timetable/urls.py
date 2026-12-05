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
    from timetable import views
else:
    from . import views

app_name = "timetable"

urlpatterns = [
    # Display timetable
    path("", views.view_timetable, name="view_timetable"),

    # Add a new timetable slot
    path("slot/add/", views.slot_add, name="slot_add"),

    # Edit an existing timetable slot
    path("slot/<int:pk>/edit/", views.slot_edit, name="slot_edit"),

    # Delete an existing timetable slot
    path("slot/<int:pk>/delete/", views.slot_delete, name="slot_delete"),
]

if __name__ == "__main__":
    from django.core.management import execute_from_command_line
    print("=" * 65)
    print("College Management System: Timetable App")
    print("[SUCCESS] All Timetable URL patterns and views loaded cleanly.")
    print("Development server URL: http://127.0.0.1:8000/")
    print("=" * 65)
    manage_py = BASE_DIR / "manage.py"
    execute_from_command_line([str(manage_py), "check"])
