"""
Service layer: business logic that sits between the HTTP routes in
main.py and the storage layer in database.py. Route handlers should
stay thin (parse request -> call here -> return); this is where rules
like "email must be unique" live.
"""

from datetime import datetime, timezone

from app.database import repository
from app.exceptions import DuplicateEmailError, StudentNotFoundError
from app.models import Student
from app.schemas import StudentCreate, StudentUpdate


def list_students() -> list[Student]:
    return repository.list_all()


def get_student(student_id: int) -> Student:
    student = repository.get(student_id)
    if student is None:
        raise StudentNotFoundError(student_id)
    return student


def create_student(data: StudentCreate) -> Student:
    if repository.get_by_email(data.email) is not None:
        raise DuplicateEmailError(data.email)

    student = Student(
        id=0,  # placeholder; the repository assigns the real id
        name=data.name,
        email=data.email,
        age=data.age,
        grade=data.grade,
    )
    return repository.create(student)


def update_student(student_id: int, data: StudentUpdate) -> Student:
    existing = repository.get(student_id)
    if existing is None:
        raise StudentNotFoundError(student_id)

    email_owner = repository.get_by_email(data.email)
    if email_owner is not None and email_owner.id != student_id:
        raise DuplicateEmailError(data.email)

    updated = Student(
        id=student_id,
        name=data.name,
        email=data.email,
        age=data.age,
        grade=data.grade,
        updated_at=datetime.now(timezone.utc),
    )
    result = repository.update(student_id, updated)
    if result is None:  # pragma: no cover - guarded above, kept for safety
        raise StudentNotFoundError(student_id)
    return result


def delete_student(student_id: int) -> None:
    if not repository.delete(student_id):
        raise StudentNotFoundError(student_id)
