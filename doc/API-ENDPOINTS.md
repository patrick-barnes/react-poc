## API Endpoints

All endpoints return JSON and are prefixed with `/api`.

### GET `/api/todos`
Fetch all todos.

**Response:**
```json
[
  { "id": 1, "title": "Learn React", "completed": false, "created_at": "2026-04-03T...", "updated_at": "2026-04-03T..." },
  { "id": 2, "title": "Build API", "completed": true, "created_at": "2026-04-03T...", "updated_at": "2026-04-03T..." }
]
```

### GET `/api/todos/:id`
Fetch a single todo by ID.

### POST `/api/todos`
Create a new todo.

**Request body:**
```json
{ "title": "New todo" }
```

**Response:** Created todo object (201 Created).

### PUT `/api/todos/:id`
Update a todo's title or completion status.

**Request body:**
```json
{ "title": "Updated title", "completed": true }
```

**Response:** Updated todo object.

### DELETE `/api/todos/:id`
Delete a todo.

**Response:** 204 No Content.
