"""
URL configuration for the todo_project.

The `urlpatterns` list routes URLs to views.  For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/

This project exposes two routes for the task API:

    /tasks/       → create and list tasks
    /tasks/<id>/  → retrieve, update and delete a single task

You can explore these endpoints via an HTTP client such as curl or Postman.
"""
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
    # Delegate task API endpoints to the todo_app.urls module
    path('', include('todo_app.urls')),
]