"""
Internal domain model.

This is deliberately separate from the Pydantic request/response
schemas in `schemas.py`. The schemas describe the shape of data
crossing the API boundary; this describes the shape of data as it is
actually stored. Keeping them separate means changing the API's public
contract (e.g. renaming a field in a response) never forces a change
to how data is persisted, and vice versa.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Student:
    id: int
    name: str
    email: str
    age: int
    grade: str
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)
