"""
Student Management REST API.

Layering:
    main.py       -> HTTP routes only (parse request, call service, return)
    crud.py       -> business logic / service layer
    database.py   -> storage (in-memory repository)
    schemas.py    -> request/response contracts (Pydantic)
    models.py     -> internal storage representation
    exceptions.py -> domain errors, translated to HTTP here
"""

from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse

from app import crud
from app.exceptions import DuplicateEmailError, StudentNotFoundError
from app.schemas import ErrorResponse, StudentCreate, StudentResponse, StudentUpdate

app = FastAPI(
    title="Student Management API",
    description="A simple REST API for managing student records.",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Exception handlers: translate domain errors into HTTP responses.
# Route handlers stay clean because they just let these exceptions bubble up.
# ---------------------------------------------------------------------------


@app.exception_handler(StudentNotFoundError)
async def student_not_found_handler(request: Request, exc: StudentNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.exception_handler(DuplicateEmailError)
async def duplicate_email_handler(request: Request, exc: DuplicateEmailError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@app.get("/", tags=["Health"], summary="Health check")
def root() -> dict:
    return {"message": "Student Management API is running", "docs": "/docs"}


@app.get(
    "/students",
    response_model=list[StudentResponse],
    status_code=status.HTTP_200_OK,
    tags=["Students"],
    summary="List all students",
)
def get_students() -> list:
    return crud.list_students()


@app.get(
    "/students/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    responses={404: {"model": ErrorResponse, "description": "Student not found"}},
    tags=["Students"],
    summary="Get a single student by ID",
)
def get_student(student_id: int):
    return crud.get_student(student_id)


@app.post(
    "/students",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse, "description": "Email already registered"}},
    tags=["Students"],
    summary="Create a new student",
)
def create_student(student: StudentCreate):
    return crud.create_student(student)


@app.put(
    "/students/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    responses={
        404: {"model": ErrorResponse, "description": "Student not found"},
        409: {"model": ErrorResponse, "description": "Email already registered"},
    },
    tags=["Students"],
    summary="Replace an existing student's data",
)
def update_student(student_id: int, student: StudentUpdate):
    return crud.update_student(student_id, student)


@app.delete(
    "/students/{student_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": ErrorResponse, "description": "Student not found"}},
    tags=["Students"],
    summary="Delete a student",
)
def delete_student(student_id: int) -> None:
    crud.delete_student(student_id)
