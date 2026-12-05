"""
WSGI config for college_management project.

It exposes the WSGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/wsgi/
"""

import logging
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_management.settings')

logger = logging.getLogger(__name__)
_SCHEMA_BOOTSTRAPPED = False


def _ensure_vercel_database_ready():
    """
    Ensure schema migrations exist on fresh Vercel deployments (ephemeral /tmp SQLite
    or a newly connected empty cloud DB) without modifying or deleting existing records.
    """
    global _SCHEMA_BOOTSTRAPPED
    if _SCHEMA_BOOTSTRAPPED:
        return

    try:
        from django.conf import settings
        from django.core.management import call_command
        from django.db import connection

        if not getattr(settings, 'IS_VERCEL', False):
            _SCHEMA_BOOTSTRAPPED = True
            return

        existing_tables = set(connection.introspection.table_names())
        required_tables = {'accounts_user', 'academics_department', 'django_session'}
        if not required_tables.issubset(existing_tables):
            call_command('migrate', '--noinput', verbosity=0)

        from academics.models import Department
        if not Department.objects.exists():
            default_departments = [
                ('Computer Science & Engineering', 'CSE', 'Software engineering, AI, and distributed systems.'),
                ('Electronics & Communication Engineering', 'ECE', 'VLSI, embedded systems, and telecommunications.'),
                ('Electrical Engineering', 'EE', 'Power systems, control engineering, and machines.'),
                ('Mechanical Engineering', 'ME', 'Thermodynamics, robotics, and manufacturing.'),
                ('Civil Engineering', 'CE', 'Structural analysis, surveying, and infrastructure.'),
                ('Information Technology', 'IT', 'Cloud computing, cybersecurity, and enterprise networks.'),
                ('CSE (Artificial Intelligence & Machine Learning)', 'AIML', 'Deep learning, NLP, and intelligent systems.'),
            ]
            for name, code, desc in default_departments:
                Department.objects.get_or_create(code=code, defaults={'name': name, 'description': desc})

        _SCHEMA_BOOTSTRAPPED = True
    except Exception as exc:
        # Log only the exception class name so no credentials/DB URIs can ever leak
        logger.warning('Vercel database bootstrap skipped (%s)', type(exc).__name__)


application = get_wsgi_application()
_ensure_vercel_database_ready()

# Vercel Python runtime looks for `app` or `application`
app = application
