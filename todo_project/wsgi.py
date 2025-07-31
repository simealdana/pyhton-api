"""
WSGI config for todo_project.

It exposes the WSGI callable as a module-level variable named ``application``.

WSGI stands for Web Server Gateway Interface.  This file allows Django to
communicate with web servers like Gunicorn, uWSGI or the built-in dev server.
"""
import os

from django.core.wsgi import get_wsgi_application  # type: ignore

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'todo_project.settings')

application = get_wsgi_application()