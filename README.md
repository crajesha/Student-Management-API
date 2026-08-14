# Student Management API

A REST API for managing student records, built with **FastAPI**.

## Features

- Full CRUD on students: list, get one, create, update, delete
- Request validation via Pydantic (types, ranges, required fields, email format)
- Meaningful HTTP status codes and JSON error bodies for every failure case
- Layered design (routes → service layer → repository) so storage can be
  swapped for a real database without touching the API layer
- Interactive API docs generated automatically (Swagger + ReDoc)
- Full test suite with `pytest`

## Project structure

```
student-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, routes, exception handlers
│   ├── crud.py           # service layer / business rules
│   ├── database.py       # in-memory repository (storage layer)
│   ├── models.py         # internal data representation
│   ├── schemas.py        # Pydantic request/response contracts
│   └── exceptions.py     # domain-level errors
├── tests/
│   ├── __init__.py
│   ├── conftest.py       # shared pytest fixtures
│   └── test_students.py  # endpoint tests
├── requirements.txt
├── .gitignore
└── README.md
```

**Why this layering?** Route handlers in `main.py` only parse requests and
call the service layer — they contain no business logic. `crud.py` owns the
rules (e.g. "email must be unique"). `database.py` owns storage, hidden
behind a small repository interface. This means the storage backend (today:
an in-memory dict) can later be replaced with SQLAlchemy + Postgres by
rewriting one file, with zero changes to routes or tests.

## Getting started

### 1. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run the API

```bash
uvicorn app.main:app --reload
```

The API is now available at `http://127.0.0.1:8000`.

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 3. Run the tests

```bash
pytest -v
```

## API reference

| Method | Endpoint             | Description              | Success | Errors        |
|--------|-----------------------|---------------------------|---------|---------------|
| GET    | `/students`           | List all students         | 200     | –             |
| GET    | `/students/{id}`      | Get a single student      | 200     | 404           |
| POST   | `/students`           | Create a student          | 201     | 409, 422      |
| PUT    | `/students/{id}`      | Replace a student's data  | 200     | 404, 409, 422 |
| DELETE | `/students/{id}`      | Delete a student          | 204     | 404           |

### Student object

```json
{
  "id": 1,
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "age": 21,
  "grade": "Sophomore",
  "created_at": "2026-08-14T10:00:00Z",
  "updated_at": "2026-08-14T10:00:00Z"
}
```

**Validation rules** (`name`, `email`, `age`, `grade` are all required on
create/update):

- `name`: 1–100 characters
- `email`: must be a valid email address, and must be unique across students
- `age`: integer, 1–120
- `grade`: 1–30 characters

### Error responses

All errors return a JSON body of the form:

```json
{ "detail": "Student with id 42 not found" }
```

| Status | Meaning                                              |
|--------|-------------------------------------------------------|
| 404    | Student with the given ID doesn't exist               |
| 409    | Email already belongs to another student               |
| 422    | Request body failed validation (bad type, out of range, missing field) |

### Example requests

```bash
# Create a student
curl -X POST http://127.0.0.1:8000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Ada Lovelace", "email": "ada@example.com", "age": 21, "grade": "Sophomore"}'

# List students
curl http://127.0.0.1:8000/students

# Get one student
curl http://127.0.0.1:8000/students/1

# Update a student
curl -X PUT http://127.0.0.1:8000/students/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Ada Lovelace", "email": "ada@example.com", "age": 22, "grade": "Junior"}'

# Delete a student
curl -X DELETE http://127.0.0.1:8000/students/1
```

## Notes on storage

Data is stored in memory and is reset whenever the server restarts. This
keeps the project runnable with no external setup (no database server, no
migrations). The repository interface in `app/database.py` is intentionally
narrow so it can be replaced with a persistent backend later — the rest of
the app doesn't know or care how storage is implemented.

## Possible next steps

- Swap the in-memory repository for SQLAlchemy + a real database
- Add pagination and filtering (`?grade=Sophomore`, `?skip=0&limit=20`) to `GET /students`
- Add authentication/authorization
- Add CI (GitHub Actions) to run `pytest` on every push
