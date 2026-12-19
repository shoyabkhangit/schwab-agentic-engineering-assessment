"""Domain models for the course waitlist service."""
from dataclasses import dataclass, field
from enum import Enum


class EnrollmentStatus(str, Enum):
    ENROLLED = "enrolled"
    WAITLISTED = "waitlisted"


@dataclass(frozen=True)
class Learner:
    learner_id: str
    prerequisites_met: bool = True


@dataclass
class CourseOffering:
    course_id: str
    capacity: int
    enrolled: list[str] = field(default_factory=list)
    waitlist: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.course_id.strip():
            raise ValueError("course_id must not be empty")
        if self.capacity < 0:
            raise ValueError("capacity must be zero or greater")
