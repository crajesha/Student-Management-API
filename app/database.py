"""
In-memory data store for students.

This project uses an in-memory repository so the API runs with zero
external setup. It's isolated behind the `StudentRepository` interface
on purpose: swapping in a real database (e.g. SQLAlchemy + SQLite/
Postgres) later only means rewriting this file, since `crud.py` and
`main.py` never touch storage details directly.
"""

import threading
from itertools import count
from typing import Optional

from app.models import Student


class StudentRepository:
    def __init__(self) -> None:
        self._students: dict[int, Student] = {}
        self._id_counter = count(1)
        self._lock = threading.Lock()

    def list_all(self) -> list[Student]:
        with self._lock:
            return list(self._students.values())

    def get(self, student_id: int) -> Optional[Student]:
        with self._lock:
            return self._students.get(student_id)

    def get_by_email(self, email: str) -> Optional[Student]:
        with self._lock:
            for student in self._students.values():
                if student.email.lower() == email.lower():
                    return student
        return None

    def create(self, student: Student) -> Student:
        with self._lock:
            student.id = next(self._id_counter)
            self._students[student.id] = student
            return student

    def update(self, student_id: int, updated: Student) -> Optional[Student]:
        with self._lock:
            existing = self._students.get(student_id)
            if existing is None:
                return None
            updated.id = student_id
            updated.created_at = existing.created_at
            self._students[student_id] = updated
            return updated

    def delete(self, student_id: int) -> bool:
        with self._lock:
            if student_id in self._students:
                del self._students[student_id]
                return True
            return False

    def clear(self) -> None:
        """Reset all state. Used by the test suite between test cases."""
        with self._lock:
            self._students.clear()
            self._id_counter = count(1)


# Module-level singleton shared by the whole app (simple dependency
# injection point — see crud.py).
repository = StudentRepository()
