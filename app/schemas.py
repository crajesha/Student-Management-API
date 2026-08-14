"""
Pydantic schemas defining the public API contract: what clients may
send in requests, and what the API guarantees in responses.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class StudentBase(BaseModel):
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Full name of the student",
        examples=["Ada Lovelace"],
    )
    email: EmailStr = Field(
        ...,
        description="Unique email address of the student",
        examples=["ada@example.com"],
    )
    age: int = Field(
        ...,
        gt=0,
        le=120,
        description="Age of the student in years",
        examples=[21],
    )
    grade: str = Field(
        ...,
        min_length=1,
        max_length=30,
        description="Grade, year, or class of the student",
        examples=["Sophomore"],
    )


class StudentCreate(StudentBase):
    """Payload for POST /students."""


class StudentUpdate(StudentBase):
    """Payload for PUT /students/{id}. Full replacement, all fields required."""


class StudentResponse(StudentBase):
    """Shape of a student as returned by the API."""

    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    """Shape of any error body returned by the API."""

    detail: str
