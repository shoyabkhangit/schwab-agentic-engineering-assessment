"""Validated domain models for the course waitlist service."""
from dataclasses import dataclass, field
from enum import Enum


class EnrollmentStatus(str, Enum):
    ENROLLED = "enrolled"
    WAITLISTED = "waitlisted"


@dataclass(frozen=True)
class Learner:
    learner_id: str
    prerequisites_met: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.learner_id, str) or not self.learner_id.strip():
            raise ValueError("learner_id must be a non-empty string")
        if not isinstance(self.prerequisites_met, bool):
            raise ValueError("prerequisites_met must be a boolean")


@dataclass
class CourseOffering:
    course_id: str
    capacity: int
    enrolled: list[str] = field(default_factory=list)
    waitlist: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not isinstance(self.course_id, str) or not self.course_id.strip():
            raise ValueError("course_id must be a non-empty string")
        if isinstance(self.capacity, bool) or not isinstance(self.capacity, int):
            raise ValueError("capacity must be an integer")
        if self.capacity < 0:
            raise ValueError("capacity must be zero or greater")
        if not isinstance(self.enrolled, list) or not isinstance(self.waitlist, list):
            raise ValueError("enrolled and waitlist must be lists")
        for collection_name, collection in (("enrolled", self.enrolled), ("waitlist", self.waitlist)):
            if any(not isinstance(item, str) or not item.strip() for item in collection):
                raise ValueError(f"{collection_name} must contain non-empty learner IDs")
