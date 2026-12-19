"""Thread-safe enrollment, drop, and FIFO waitlist promotion service."""
from __future__ import annotations

from threading import RLock
from typing import Iterable

from .models import CourseOffering, EnrollmentStatus, Learner


class EnrollmentError(ValueError):
    """Raised when an enrollment request is invalid."""


class EnrollmentService:
    """Manage one course offering with atomic, in-process state transitions.

    Ineligible waitlisted learners are removed and skipped during promotion.
    Prerequisite eligibility is checked both when joining and when promoted.
    """

    def __init__(self, offering: CourseOffering, learners: Iterable[Learner]):
        if not isinstance(offering, CourseOffering):
            raise ValueError("offering must be a CourseOffering")
        learner_records = list(learners)
        learner_map: dict[str, Learner] = {}
        for learner in learner_records:
            if not isinstance(learner, Learner):
                raise ValueError("learners must contain Learner records")
            learner_id = learner.learner_id
            if learner_id in learner_map:
                raise ValueError(f"Duplicate learner ID: {learner_id}")
            learner_map[learner_id] = learner

        # Own a copy so callers cannot mutate service state through the input object.
        self._offering = CourseOffering(
            course_id=offering.course_id,
            capacity=offering.capacity,
            enrolled=list(offering.enrolled),
            waitlist=list(offering.waitlist),
        )
        self._learners = learner_map
        self._lock = RLock()
        self._validate_initial_state()

    def _validate_initial_state(self) -> None:
        enrolled = self._offering.enrolled
        waitlist = self._offering.waitlist
        if len(set(enrolled)) != len(enrolled):
            raise ValueError("Initial enrolled list contains duplicates")
        if len(set(waitlist)) != len(waitlist):
            raise ValueError("Initial waitlist contains duplicates")
        if set(enrolled) & set(waitlist):
            raise ValueError("A learner cannot be both enrolled and waitlisted")
        if len(enrolled) > self._offering.capacity:
            raise ValueError("Initial enrollment exceeds course capacity")
        unknown = (set(enrolled) | set(waitlist)) - set(self._learners)
        if unknown:
            raise ValueError(f"Unknown learner IDs in initial state: {sorted(unknown)}")

    def _learner(self, learner_id: str) -> Learner:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise EnrollmentError("learner_id must be a non-empty string")
        learner = self._learners.get(learner_id)
        if learner is None:
            raise EnrollmentError(f"Unknown learner: {learner_id}")
        return learner

    def enroll(self, learner_id: str) -> EnrollmentStatus:
        with self._lock:
            learner = self._learner(learner_id)
            if learner_id in self._offering.enrolled:
                raise EnrollmentError(f"Learner {learner_id} is already enrolled")
            if learner_id in self._offering.waitlist:
                raise EnrollmentError(f"Learner {learner_id} is already waitlisted")
            if not learner.prerequisites_met:
                raise EnrollmentError(f"Learner {learner_id} does not meet prerequisites")

            if len(self._offering.enrolled) < self._offering.capacity:
                self._offering.enrolled.append(learner_id)
                return EnrollmentStatus.ENROLLED

            self._offering.waitlist.append(learner_id)
            return EnrollmentStatus.WAITLISTED

    def drop(self, learner_id: str) -> str | None:
        """Drop an enrolled learner and return the promoted learner ID, if any."""
        with self._lock:
            self._learner(learner_id)
            if learner_id not in self._offering.enrolled:
                raise EnrollmentError(f"Learner {learner_id} is not currently enrolled")
            self._offering.enrolled.remove(learner_id)
            return self._promote_next_eligible()

    def update_prerequisite_status(self, learner_id: str, prerequisites_met: bool) -> None:
        """Update eligibility safely, including for learners already waitlisted."""
        if not isinstance(prerequisites_met, bool):
            raise EnrollmentError("prerequisites_met must be a boolean")
        with self._lock:
            current = self._learner(learner_id)
            self._learners[learner_id] = Learner(learner_id, prerequisites_met)

    def _promote_next_eligible(self) -> str | None:
        while self._offering.waitlist and len(self._offering.enrolled) < self._offering.capacity:
            candidate_id = self._offering.waitlist.pop(0)
            if self._learners[candidate_id].prerequisites_met:
                self._offering.enrolled.append(candidate_id)
                return candidate_id
        return None

    def snapshot(self) -> dict[str, object]:
        """Return a defensive, JSON-friendly copy of the current service state."""
        with self._lock:
            enrolled = list(self._offering.enrolled)
            waitlist = list(self._offering.waitlist)
            return {
                "course_id": self._offering.course_id,
                "capacity": self._offering.capacity,
                "available_seats": self._offering.capacity - len(enrolled),
                "enrolled": enrolled,
                "waitlist": waitlist,
            }
