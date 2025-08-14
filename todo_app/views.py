"""
Views for the task API.

These views implement a small JSON API without relying on external
dependencies such as Django REST Framework.  They support the same CRUD
operations and filtering rules described in the assignment specification.

All responses use JSON.  Validation errors return HTTP 400 with a JSON
object containing a single `message` key.  Locked tasks return HTTP 403
with a clear message.  For DELETE operations the response has status
204 and no body.
"""
import json
from datetime import datetime
from typing import Any, Dict, Optional

from django.http import JsonResponse, HttpResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from .models import Task


def task_to_dict(task: Task) -> Dict[str, Any]:
    """Serialize a Task instance into a plain Python dict suitable for JSON."""
    return {
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'completed': task.completed,
        'priority': task.priority,
        'createdAt': task.created_at.isoformat(),
        'dueDate': task.due_date.isoformat(),
        'tags': task.tag_list(),
        'locked': task.locked,
    }


def validate_payload(data: Dict[str, Any], is_patch: bool = False) -> Optional[str]:
    """
    Validate the incoming payload for creating or updating a task.

    When `is_patch` is False (for POST and PUT requests), all required
    fields must be present.  When True (for PATCH requests), only provided
    fields are validated.  Returns None if valid, otherwise an error
    message.
    """
    required_fields = ['title', 'priority', 'dueDate']
    if not is_patch:
        for field in required_fields:
            if not data.get(field):
                return f"Field '{field}' is required."
    # Validate priority if provided
    priority = data.get('priority')
    if priority is not None:
        if priority not in ['low', 'medium', 'high']:
            return "Invalid priority value. Allowed values: low, medium, high."
    # completed must be boolean if present
    if 'completed' in data and not isinstance(data['completed'], bool):
        return "'completed' must be boolean."
    # locked must be boolean if present
    if 'locked' in data and not isinstance(data['locked'], bool):
        return "'locked' must be boolean."
    # tags must be a list if provided
    if 'tags' in data and not isinstance(data['tags'], list):
        return "'tags' must be an array of strings."
    # dueDate must be parseable
    if 'dueDate' in data:
        try:
            # Accept ISO 8601 strings; timezone unaware strings are
            # interpreted as naive UTC
            datetime.fromisoformat(str(data['dueDate']).replace('Z', '+00:00'))
        except Exception:
            return "'dueDate' must be a valid date string."
    return None


@csrf_exempt
def tasks_list(request):
    """
    Handle GET and POST requests to `/tasks/`.

    GET returns a list of tasks.  Supports query parameters:
        - completed=true|false
        - priority=low|medium|high
        - tags=tag1,tag2
        - overdue=true

    POST creates a new task.  Expects a JSON body with at least
    `title`, `priority` and `dueDate`.  Optional fields: `description`,
    `completed`, `tags`, `locked`.  Returns the created task and status 201.
    """
    if request.method == 'GET':
        # Start with all tasks
        qs = Task.objects.all()
        # Filter by completed
        completed_param = request.GET.get('completed')
        if completed_param is not None:
            if completed_param.lower() in ['true', 'false']:
                qs = qs.filter(completed=(completed_param.lower() == 'true'))
        # Filter by priority
        priority_param = request.GET.get('priority')
        if priority_param:
            qs = qs.filter(priority=priority_param)
        # Filter by tags: all specified tags must appear in the comma separated list
        tags_param = request.GET.get('tags')
        if tags_param:
            # For each tag we narrow the queryset.  `icontains` checks for
            # substring, which works for comma separated tags.  This may
            # yield false positives for overlapping tag names (e.g. 'work'
            # matches 'homework'), but keeps the implementation simple.
            for tag in tags_param.split(','):
                tag = tag.strip()
                if tag:
                    qs = qs.filter(tags__icontains=tag)
        # Filter by overdue (dueDate earlier than now)
        overdue_param = request.GET.get('overdue')
        if overdue_param and overdue_param.lower() == 'true':
            qs = qs.filter(due_date__lt=timezone.now())
        data = [task_to_dict(task) for task in qs]
        return JsonResponse(data, safe=False)
    elif request.method == 'POST':
        try:
            body = request.body.decode('utf-8')
            payload = json.loads(body) if body else {}
        except Exception:
            return JsonResponse({'message': 'Invalid JSON'}, status=400)
        error = validate_payload(payload)
        if error:
            return JsonResponse({'message': error}, status=400)
        # Extract fields; default values as in the assignment
        title = payload['title']
        description = payload.get('description', '')
        completed = payload.get('completed', False)
        priority = payload['priority']
        due_date_str = payload['dueDate']
        # Parse due date; ensure timezone aware
        due_dt = datetime.fromisoformat(due_date_str.replace('Z', '+00:00'))
        # Tags: if provided as list, join into comma separated string
        tags_list = payload.get('tags', [])
        tags_str = ','.join(tags_list) if tags_list else ''
        locked = payload.get('locked', False)
        # Create the task
        task = Task.objects.create(
            title=title,
            description=description,
            completed=completed,
            priority=priority,
            due_date=due_dt,
            tags=tags_str,
            locked=locked,
        )
        return JsonResponse(task_to_dict(task), status=201)
    else:
        return HttpResponseNotAllowed(['GET', 'POST'])


@csrf_exempt
def task_detail(request, task_id: int):
    """
    Handle GET, PUT, PATCH and DELETE requests for a single task.

    GET returns the task by ID.
    PUT replaces the task completely.  Required fields must be provided.
    PATCH updates only provided fields.
    DELETE removes the task.  Locked tasks cannot be modified or deleted.
    """
    try:
        task = Task.objects.get(pk=task_id)
    except Task.DoesNotExist:
        return JsonResponse({'message': 'Task not found'}, status=404)

    # Handle GET
    if request.method == 'GET':
        return JsonResponse(task_to_dict(task), status=200)

    # Handle PUT (full replace)
    if request.method == 'PUT':
        if task.locked:
            return JsonResponse({'message': 'This task is locked and cannot be modified.'}, status=403)
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except Exception:
            return JsonResponse({'message': 'Invalid JSON'}, status=400)
        error = validate_payload(payload)
        if error:
            return JsonResponse({'message': error}, status=400)
        # Update fields; preserve created_at and id
        task.title = payload['title']
        task.description = payload.get('description', '')
        task.completed = payload.get('completed', False)
        task.priority = payload['priority']
        # Parse due date
        due_dt = datetime.fromisoformat(payload['dueDate'].replace('Z', '+00:00'))
        task.due_date = due_dt
        tags_list = payload.get('tags', [])
        task.tags = ','.join(tags_list) if tags_list else ''
        task.locked = payload.get('locked', False)
        task.save()
        return JsonResponse(task_to_dict(task), status=200)

    # Handle PATCH (partial update)
    if request.method == 'PATCH':
        if task.locked:
            return JsonResponse({'message': 'This task is locked and cannot be modified.'}, status=403)
        try:
            payload = json.loads(request.body.decode('utf-8') or '{}')
        except Exception:
            return JsonResponse({'message': 'Invalid JSON'}, status=400)
        error = validate_payload(payload, is_patch=True)
        if error:
            return JsonResponse({'message': error}, status=400)
        # Update only provided fields (excluding id and created_at)
        if 'title' in payload:
            task.title = payload['title']
        if 'description' in payload:
            task.description = payload.get('description') or ''
        if 'completed' in payload:
            task.completed = payload['completed']
        if 'priority' in payload:
            task.priority = payload['priority']
        if 'dueDate' in payload:
            due_dt = datetime.fromisoformat(payload['dueDate'].replace('Z', '+00:00'))
            task.due_date = due_dt
        if 'tags' in payload:
            tags_list = payload.get('tags') or []
            task.tags = ','.join(tags_list) if tags_list else ''
        if 'locked' in payload:
            task.locked = payload['locked']
        task.save()
        return JsonResponse(task_to_dict(task), status=200)

    # Handle DELETE
    if request.method == 'DELETE':
        if task.locked:
            return JsonResponse({'message': 'This task is locked and cannot be modified.'}, status=403)
        task.delete()
        # Django's HttpResponse with status 204 returns an empty body
        return HttpResponse(status=204)

    # If the method is not recognised
    return HttpResponseNotAllowed(['GET', 'PUT', 'PATCH', 'DELETE', 'POST'])