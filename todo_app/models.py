"""
Database models for the todo_app.

The `Task` model captures the fields required for the to‑do items.  It uses
choices for the priority field, automatically sets `created_at`, and stores
tags as a comma‑separated list.  You can extend this model or normalise
tags into a separate table if needed.
"""
from django.db import models


class Task(models.Model):
    """Represents a to‑do item with optional metadata and a lock flag."""

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    priority = models.CharField(max_length=6, choices=PRIORITY_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    tags = models.CharField(max_length=255, blank=True)
    locked = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.title} (id={self.id})"

    def tag_list(self) -> list[str]:
        """Return the list of tags as a list of strings."""
        if not self.tags:
            return []
        return [t.strip() for t in self.tags.split(',') if t.strip()]
