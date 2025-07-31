"""
URL patterns for the `todo_app`.

This module defines the routes for interacting with the task API.  The
patterns include both a version with and without a trailing slash for
convenience.
"""
from django.urls import path
from . import views


urlpatterns = [
    # List and create tasks
    path('tasks/', views.tasks_list, name='tasks_list'),
    path('tasks', views.tasks_list),
    # Retrieve, update and delete a single task by ID
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>', views.task_detail),
]