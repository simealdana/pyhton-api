# Django Todo API

This repository contains an implementation of the Todo API built with
[Django](https://www.djangoproject.com/).  It provides the same functionality
described in the assignment – full CRUD for tasks, rich filtering and an
optional locking mechanism – but leverages Django’s model layer to persist
data in a SQLite database.

## Prerequisites

* Python 3.9 or later
* [Django](https://docs.djangoproject.com/en/4.2/topics/install/) 4.x

You can install Django using pip:

```bash
pip install django
```

## Setup

1. Clone or extract the `todo-django` folder from this repository.
2. Navigate into the project directory:

   ```bash
   cd todo-django
   ```
3. Apply database migrations to set up the `Task` model:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
4. Start the development server:

   ```bash
   python manage.py runserver
   ```

   By default the server runs on `http://127.0.0.1:8000/`.  You can change the port by adding `--port` (e.g. `python manage.py runserver 8080`).

## API Endpoints

### Create a Task

`POST /tasks/`

Request body (JSON):

```json
{
  "title": "Buy milk",
  "description": "Go to the store and buy skimmed milk",
  "priority": "high",
  "dueDate": "2025-07-05T23:59:00Z",
  "tags": ["shopping", "urgent"],
  "locked": false
}
```

A successful response returns status `201 Created` and the created task.  Fields `completed` and `locked` default to `false` if omitted.

### List Tasks

`GET /tasks/`

Query parameters (all optional):

- `completed=true|false` – filter by completion status.
- `priority=low|medium|high` – filter by priority.
- `tags=tag1,tag2` – return tasks that include all specified tags.
- `overdue=true` – return tasks with a due date earlier than now.

Example: list uncompleted high‑priority tasks tagged *work*:

```
GET /tasks/?completed=false&priority=high&tags=work
```

### Retrieve, Update, or Delete a Task

`GET /tasks/<id>/` – get a single task by ID.

`PUT /tasks/<id>/` – full replacement.  Required fields (`title`, `priority`, `dueDate`) must be provided.

`PATCH /tasks/<id>/` – partial update.  Only supplied fields are updated.

`DELETE /tasks/<id>/` – delete the task.

**Locked tasks**: When a task’s `locked` field is `true`, any attempt to modify or delete it will return status `403 Forbidden` and a message:

```json
{
  "message": "This task is locked and cannot be modified."
}
```

## Running in a Virtual Environment (Recommended)

To avoid interfering with system Python packages, consider using a virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # On Windows use venv\Scripts\activate
pip install django
python manage.py migrate
python manage.py runserver
```

## Notes

* The API uses SQLite by default (`db.sqlite3` in the project root).  You can configure a different database in `todo_project/settings.py`.
* CSRF protection is disabled on the API endpoints using `@csrf_exempt` for simplicity.  In a production setting you should integrate proper authentication and CSRF protection.
* Tags are stored as a comma‑separated string in the `tags` field.  Filtering uses a simple `icontains` lookup, which may match partial tag names.  Feel free to normalise tags into a separate model for more robust behaviour.

---

This Django implementation provides the same features as the in‑memory Node.js version but persists data and can be extended with Django’s rich ecosystem.