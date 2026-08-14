"""
Domain-level exceptions.

Raised by the service layer (`crud.py`) and translated into proper
HTTP responses by the exception handlers registered in `main.py`.
Keeping these as plain exceptions (instead of raising HTTPException
deep in business logic) keeps the service layer framework-agnostic.
"""


class StudentNotFoundError(Exception):
    def __init__(self, student_id: int):
        self.student_id = student_id
        super().__init__(f"Student with id {student_id} not found")


class DuplicateEmailError(Exception):
    def __init__(self, email: str):
        self.email = email
        super().__init__(f"A student with email '{email}' already exists")
